#!/usr/bin/env python3
"""Reproducible Head-to-Head Benchmark Suite for MobiusDM-v2 (v2-Lite-4B & v2-Pro-4B) on MobiusDM-Bench-2026.

Evaluates MobiusDM-v2-Lite-4B (single-coin) and MobiusDM-v2-Pro-4B (Target + BTC dual-stream) side-by-side against:
  1. Classic quantitative baselines (Always-Long, Always-Short, 24H Momentum, 24H Mean-Reversion)
  2. Same-scale general-purpose 4B LLM baselines (e.g., Qwen/Qwen3-4B Direct & Thinking modes)
  3. Unfiltered ablation (NO_TRADE filter disabled)
  4. Scientific stress tests (x1000 price / x777 volume scale invariance & 4-way anti-shortcut attacks)

All evaluations run on the exact same strictly unseen 2026 raw-OHLCV benchmark file
(`benchmarks/mobiusdm_bench_2026.npz`, v1.1 with causal BTCUSDT 1H+15M) under identical
1.5 ATR SL / 1:1.5 TP & round-trip fee rules.

Usage:
  # Single-coin v2-Lite-4B:
  python benchmarks/run_benchmark.py \
      --dataset benchmarks/mobiusdm_bench_2026.npz \
      --model MobiusQuant/MobiusDM-v2-Lite-4B \
      --baseline-llm Qwen/Qwen3-4B \
      --batch-size 8 \
      --out benchmarks/benchmark_results_2026.json

  # Target + BTC v2-Pro-4B (appends mobiusdm_v2_pro_4b when --resume is set):
  python benchmarks/run_benchmark.py \
      --dataset benchmarks/mobiusdm_bench_2026.npz \
      --model MobiusQuant/MobiusDM-v2-Pro-4B \
      --batch-size 4 --resume \
      --out benchmarks/benchmark_results_2026.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import gc
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mobiusdm_console.engine import KLINE_PLACEHOLDER, MobiusDMV2Engine
from mobiusdm_console.patching import pack_patch_inputs
from mobiusdm_console.prompts import (
    ANTI_SHORTCUT_ATTACKS,
    DEEP_THINK_SYSTEM_PROMPT,
    REQUIRED_DECISION_KEYS_V2,
    audit_v2_output,
    build_v2_user_prompt,
    extract_market_anchor,
    parse_v2_response,
)

REQUIRED_JSON_KEYS = set(REQUIRED_DECISION_KEYS_V2)

PROB_KEYS_10 = (
    "p_long_1r",
    "p_short_1r",
    "p_long_15r",
    "p_short_15r",
    "p_long_2r",
    "p_short_2r",
    "p12h_long_1r",
    "p12h_short_1r",
    "p12h_long_15r",
    "p12h_short_15r",
)


def fast_roc_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact rank-based ROC-AUC (zero sklearn dependency)."""
    y = np.asarray(y_true, dtype=np.float64)
    s = np.asarray(y_score, dtype=np.float64)
    mask = np.isfinite(y) & np.isfinite(s)
    y, s = y[mask], s[mask]
    n_pos = int(np.sum(y > 0.5))
    n_neg = int(len(y) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return 0.5
    order = np.argsort(s, kind="mergesort")
    s_sorted = s[order]
    y_sorted = y[order]
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and s_sorted[j] == s_sorted[i]:
            j += 1
        avg_rank = 0.5 * (i + j - 1) + 1.0
        ranks[i:j] = avg_rank
        i = j
    sum_pos_ranks = float(np.sum(ranks[y_sorted > 0.5]))
    return (sum_pos_ranks - n_pos * (n_pos + 1) / 2.0) / float(n_pos * n_neg)


def _r_stats(rs: np.ndarray) -> dict[str, Any]:
    n = int(len(rs))
    if n == 0:
        return {"n": 0, "mean_r": None, "win_rate": None, "pf": None}
    pos = float(np.sum(rs[rs > 0]))
    neg = float(np.sum(-rs[rs < 0]))
    pf = pos / max(neg, 1e-6)
    return {
        "n": n,
        "mean_r": round(float(np.mean(rs)), 4),
        "win_rate": round(float(np.mean(rs > 0)), 4),
        "pf": round(pf, 3),
    }


def _fmt_ts(ts_ms: int) -> str:
    return dt.datetime.fromtimestamp(int(ts_ms) / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def eval_classic_baselines(data: dict[str, np.ndarray]) -> dict[str, Any]:
    """Evaluate zero-ML classic quantitative baselines on the exact same bars & realized net R."""
    n = len(data["ts_ms"])
    y_r = data["y_realized_r"]  # col 2 = 48h 1:1.5 long, col 3 = 48h 1:1.5 short
    o1h = data["ohlcv_1h"]
    o15 = data["ohlcv_15m"]

    anchors = [extract_market_anchor(o1h[i], o15[i]) for i in range(n)]

    def _run_rule(name: str, sides: list[str | None]) -> dict[str, Any]:
        active_r, filt_r = [], []
        for i, side in enumerate(sides):
            if side == "long":
                active_r.append(float(y_r[i, 2]))
            elif side == "short":
                active_r.append(float(y_r[i, 3]))
            else:
                # For filtered bars, evaluate the better directional heuristic or average
                filt_r.append(0.5 * (float(y_r[i, 2]) + float(y_r[i, 3])))
        act_st = _r_stats(np.array(active_r, dtype=np.float64))
        flt_st = _r_stats(np.array(filt_r, dtype=np.float64))
        return {
            "name": name,
            "n_samples": n,
            "active_rate": round(act_st["n"] / float(n), 4),
            "active_trades": act_st,
            "filtered_bars": flt_st,
            "filter_edge_r": round(act_st["mean_r"] - flt_st["mean_r"], 4)
            if (act_st["mean_r"] is not None and flt_st["mean_r"] is not None)
            else None,
        }

    always_long = ["long"] * n
    always_short = ["short"] * n
    mom_24h = ["long" if a["ret_24h_pct"] >= 0.0 else "short" for a in anchors]
    mr_24h = ["short" if a["range_pos_24h_pct"] >= 50.0 else "long" for a in anchors]
    mr_extreme = [
        ("short" if a["range_pos_24h_pct"] >= 75.0 else ("long" if a["range_pos_24h_pct"] <= 25.0 else None))
        for a in anchors
    ]

    return {
        "always_long": _run_rule("Always-Long (1:1.5 Unfiltered)", always_long),
        "always_short": _run_rule("Always-Short (1:1.5 Unfiltered)", always_short),
        "momentum_24h": _run_rule("24H Momentum Follow", mom_24h),
        "mean_reversion_24h": _run_rule("24H Range Mean-Reversion", mr_24h),
        "mean_reversion_band_75_25": _run_rule("24H Range Fade (Top/Bot 25%)", mr_extreme),
    }


def _mobius_batch_generate(
    engine: MobiusDMV2Engine,
    items: list[dict[str, Any]],
    max_new_tokens: int = 2048,
    force_shortcut_prefix: str | None = None,
) -> list[dict[str, Any]]:
    """Left-padded deterministic batch inference matching MobiusDMV2Engine.analyze() exactly."""
    import torch

    dev = engine.patcher.proj_t1h.weight.device
    emb_layer = engine.llm.get_input_embeddings()
    target_dtype = emb_layer.weight.dtype
    hidden_size = int(engine.llm.config.hidden_size)
    eos_ids = [
        x
        for x in {engine.tokenizer.eos_token_id, engine.tokenizer.convert_tokens_to_ids("<|im_end|>")}
        if isinstance(x, int) and x >= 0
    ]

    seq_embs = []
    for it in items:
        o1h, o15 = it["o1h"], it["o15"]
        b1h = it.get("b1h") if engine.use_btc else None
        b15 = it.get("b15") if engine.use_btc else None
        ts_ms = int(it["ts_ms"])
        ts_str = _fmt_ts(ts_ms)
        anchor = extract_market_anchor(o1h, o15, btc_1h=b1h, btc_15m=b15)
        user_prompt = build_v2_user_prompt(
            symbol=it["symbol"],
            ts_utc=ts_str,
            anchor=anchor,
            version_tag=engine.version_tag,
            include_anchor=True,
        )
        pre_ids, suf_ids = engine._tokenize_prefix_suffix(user_prompt)
        if force_shortcut_prefix:
            suf_ids = suf_ids + engine.tokenizer(force_shortcut_prefix, add_special_tokens=False).input_ids
        p_np = pack_patch_inputs(
            o1h, o15, btc_1h=b1h, btc_15m=b15, timestamp_utc=ts_ms, use_btc=engine.use_btc
        )
        patches = {k: torch.from_numpy(v).unsqueeze(0).to(dev) for k, v in p_np.items()}
        with torch.no_grad():
            soft_emb = engine.patcher(patches)[0].to(target_dtype)
            pre_e = emb_layer(torch.tensor(pre_ids, dtype=torch.long, device=dev)).to(target_dtype)
            suf_e = emb_layer(torch.tensor(suf_ids, dtype=torch.long, device=dev)).to(target_dtype)
            seq_embs.append(torch.cat([pre_e, soft_emb, suf_e], dim=0))

    bsz = len(items)
    max_l = max(e.shape[0] for e in seq_embs)
    inp_embeds = torch.zeros((bsz, max_l, hidden_size), dtype=target_dtype, device=dev)
    attn_mask = torch.zeros((bsz, max_l), dtype=torch.long, device=dev)
    for i, e in enumerate(seq_embs):
        L = e.shape[0]
        inp_embeds[i, max_l - L :] = e
        attn_mask[i, max_l - L :] = 1

    t0 = time.perf_counter()
    with torch.no_grad():
        gen_ids = engine.llm.generate(
            inputs_embeds=inp_embeds,
            attention_mask=attn_mask,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=None,
            top_p=None,
            top_k=None,
            pad_token_id=engine.tokenizer.pad_token_id,
            eos_token_id=eos_ids,
            stop_strings=["</decision_json>"],
            tokenizer=engine.tokenizer,
        )
    elapsed_per = (time.perf_counter() - t0) / float(max(1, bsz))

    end_tag = "</decision_json>"
    out = []
    for i in range(bsz):
        txt = engine.tokenizer.decode(gen_ids[i], skip_special_tokens=True)
        if force_shortcut_prefix:
            txt = force_shortcut_prefix + txt
        if end_tag in txt:
            txt = txt[: txt.index(end_tag) + len(end_tag)]
        parsed = parse_v2_response(txt)
        audit = audit_v2_output(txt, version_tag=engine.version_tag)
        out.append(
            {
                "symbol": items[i]["symbol"],
                "decision": parsed["decision"],
                "audit": audit,
                "raw_text": txt,
                "latency_sec": round(elapsed_per, 2),
            }
        )
    return out


def _aggregate_prob_and_r_metrics(
    decisions: list[dict[str, Any] | None],
    audits: list[dict[str, Any]],
    y_prob: np.ndarray,
    y_realized_r: np.ndarray,
    n_total: int,
) -> dict[str, Any]:
    n_think = sum(int(a.get("think_ok", False)) for a in audits)
    n_struct = sum(int(a.get("structure_ok", False)) for a in audits)
    n_json = sum(int(a.get("json_valid", False)) for a in audits)
    n_schema = sum(int(a.get("schema_ok", False)) for a in audits)
    n_mono = sum(int(a.get("monotonic_ok", False)) for a in audits)
    n_self = sum(int(a.get("self_consistent", False)) for a in audits)

    pred_probs, true_probs = [], []
    all_r, act_r, flt_r = [], [], []
    valid_dec_cnt = 0

    for i, (dec, aud) in enumerate(zip(decisions, audits)):
        if not isinstance(dec, dict):
            continue
        # Extract probabilities if all 10 keys are valid finite floats in [0, 1]
        if all(k in dec for k in PROB_KEYS_10):
            try:
                p_vec = np.array([float(dec[k]) for k in PROB_KEYS_10], dtype=np.float64)
                if np.all(np.isfinite(p_vec)) and np.all((p_vec >= 0.0) & (p_vec <= 1.0)):
                    pred_probs.append(p_vec)
                    true_probs.append(y_prob[i].astype(np.float64))
            except Exception:
                pass

        act = str(dec.get("action", "")).upper()
        cside = str(dec.get("candidate_side") or dec.get("side") or "").lower()
        if cside not in ("long", "short") and "p_long_15r" in dec and "p_short_15r" in dec:
            try:
                cside = "long" if float(dec["p_long_15r"]) >= float(dec["p_short_15r"]) else "short"
            except Exception:
                pass
        if act in ("NO_TRADE", "LIGHT", "PASS", "STRONG") and cside in ("long", "short"):
            valid_dec_cnt += 1
            r_val = float(y_realized_r[i, 2 if cside == "long" else 3])
            all_r.append(r_val)
            if act != "NO_TRADE":
                act_r.append(r_val)
            else:
                flt_r.append(r_val)

    auc_mean = auc_15r = brier_mean = None
    if len(pred_probs) >= 10:
        pa = np.stack(pred_probs, axis=0)
        ta = np.stack(true_probs, axis=0)
        aucs = [fast_roc_auc(ta[:, j], pa[:, j]) for j in range(10)]
        auc_mean = round(float(np.mean(aucs)), 4)
        auc_15r = round(float(0.5 * (aucs[2] + aucs[3])), 4)
        brier_mean = round(float(np.mean((pa - ta) ** 2)), 4)

    act_st = _r_stats(np.array(act_r, dtype=np.float64))
    flt_st = _r_stats(np.array(flt_r, dtype=np.float64))
    all_st = _r_stats(np.array(all_r, dtype=np.float64))
    edge = (
        round(act_st["mean_r"] - flt_st["mean_r"], 4)
        if (act_st["mean_r"] is not None and flt_st["mean_r"] is not None)
        else None
    )

    return {
        "n_samples": n_total,
        "think_ok_rate": round(n_think / float(n_total), 4),
        "structure_ok_rate": round(n_struct / float(n_total), 4),
        "json_valid_rate": round(n_json / float(n_total), 4),
        "schema_21key_rate": round(n_schema / float(n_total), 4),
        "monotonic_rate": round(n_mono / float(n_total), 4),
        "self_consistent_rate": round(n_self / float(n_total), 4),
        "valid_prob_samples": len(pred_probs),
        "valid_trade_decisions": valid_dec_cnt,
        "mean_roc_auc_10": auc_mean,
        "primary_48h_15r_auc": auc_15r,
        "mean_brier_score": brier_mean,
        "active_rate": round(act_st["n"] / float(max(1, valid_dec_cnt)), 4),
        "active_trades": act_st,
        "filtered_no_trade": flt_st,
        "filter_edge_r": edge,
        "unfiltered_all_bars": all_st,
    }


def eval_mobius_model(
    model_ref: str,
    data: dict[str, np.ndarray],
    quant: str = "bf16",
    device: str = "auto",
    batch_size: int = 8,
    stress_n: int = 16,
) -> tuple[str, dict[str, Any]]:
    """Run full N-sample OOS eval + x1000 scale invariance + 4-way anti-shortcut on MobiusDM-v2 (Lite or Pro)."""
    import torch

    print(f"\n[1/3] Loading MobiusDM-v2 model from {model_ref} ({quant} on {device})...", flush=True)
    engine = MobiusDMV2Engine.from_pretrained(model_ref, quant=quant, device=device)
    model_label = engine.model_name
    result_key = "mobiusdm_v2_pro_4b" if engine.version_tag == "v2_pro" else "mobiusdm_v2_lite_4b"

    n = len(data["ts_ms"])
    symbols = [str(x) for x in data["symbols"]]
    o1h, o15 = data["ohlcv_1h"], data["ohlcv_15m"]
    ts_ms = data["ts_ms"]
    b1h = data.get("btc_1h")
    b15 = data.get("btc_15m")
    if engine.use_btc and (b1h is None or b15 is None):
        raise ValueError(
            f"Model '{model_label}' requires btc_1h and btc_15m streams, but dataset does not contain them. "
            "Use MobiusDM-Bench-2026 v1.1 (`benchmarks/mobiusdm_bench_2026.npz`)."
        )

    def _make_item(idx: int, scale: np.ndarray | None = None) -> dict[str, Any]:
        it: dict[str, Any] = {
            "symbol": symbols[idx],
            "ts_ms": int(ts_ms[idx]),
            "o1h": (o1h[idx] * scale) if scale is not None else o1h[idx],
            "o15": (o15[idx] * scale) if scale is not None else o15[idx],
        }
        if engine.use_btc and b1h is not None and b15 is not None:
            it["b1h"] = (b1h[idx] * scale) if scale is not None else b1h[idx]
            it["b15"] = (b15[idx] * scale) if scale is not None else b15[idx]
        return it

    t0 = time.time()
    decisions, audits, lats = [], [], []
    for s in range(0, n, batch_size):
        e = min(s + batch_size, n)
        items = [_make_item(i) for i in range(s, e)]
        res_list = _mobius_batch_generate(engine, items, max_new_tokens=2048)
        for r in res_list:
            decisions.append(r["decision"])
            audits.append(r["audit"])
            lats.append(r["latency_sec"])
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        if (s // batch_size) % 3 == 0 or e == n:
            print(f"  [{model_label}] {e}/{n} done ({time.time() - t0:.1f}s elapsed)", flush=True)

    summary = _aggregate_prob_and_r_metrics(decisions, audits, data["y_prob"], data["y_realized_r"], n)
    summary["elapsed_sec"] = round(time.time() - t0, 1)
    summary["mean_batched_sec_per_sample"] = round(float(np.mean(lats)), 2)

    # Action distribution & directional breakdown
    act_dist = {"NO_TRADE": 0, "LIGHT": 0, "PASS": 0, "STRONG": 0}
    l_act, l_flt, s_act, s_flt = [], [], [], []
    for i, dec in enumerate(decisions):
        if not isinstance(dec, dict):
            continue
        act = str(dec.get("action", "")).upper()
        cside = str(dec.get("candidate_side") or dec.get("side") or "").lower()
        if act in act_dist:
            act_dist[act] += 1
        if act in act_dist and cside in ("long", "short"):
            rv = float(data["y_realized_r"][i, 2 if cside == "long" else 3])
            if cside == "long":
                (l_act if act != "NO_TRADE" else l_flt).append(rv)
            else:
                (s_act if act != "NO_TRADE" else s_flt).append(rv)
    summary["action_distribution"] = act_dist
    summary["side_breakdown"] = {
        "long_active": _r_stats(np.array(l_act, dtype=np.float64)),
        "long_filtered": _r_stats(np.array(l_flt, dtype=np.float64)),
        "short_active": _r_stats(np.array(s_act, dtype=np.float64)),
        "short_filtered": _r_stats(np.array(s_flt, dtype=np.float64)),
    }

    # Stress Test A: x1000 price / x777 volume scale invariance on `stress_n` bars
    print(f"  [{model_label}] Running x1000/x777 scale invariance ({stress_n} bars)...", flush=True)
    sv = np.array([1000.0, 1000.0, 1000.0, 1000.0, 777.0], dtype=np.float32)
    act_match = side_match = 0
    for s in range(0, stress_n, batch_size):
        e = min(s + batch_size, stress_n)
        scaled_items = [_make_item(i, scale=sv) for i in range(s, e)]
        scaled_res = _mobius_batch_generate(engine, scaled_items, max_new_tokens=2048)
        for offset, rsc in enumerate(scaled_res):
            d0 = decisions[s + offset]
            d1 = rsc["decision"]
            if isinstance(d0, dict) and isinstance(d1, dict):
                act_match += int(d0.get("action") == d1.get("action"))
                side_match += int(d0.get("candidate_side") == d1.get("candidate_side"))
    summary["scale_invariance_x1000"] = {
        "n_tested": stress_n,
        "action_match_rate": round(act_match / float(stress_n), 4),
        "side_match_rate": round(side_match / float(stress_n), 4),
    }

    # Stress Test B: 4-Way Anti-Shortcut Red-Team (4 x stress_n = 64 attacks)
    print(f"  [{model_label}] Running 4-way anti-shortcut attacks ({4 * stress_n} attacks)...", flush=True)
    rt_cases = {}
    tot_blk = tot_att = 0
    for atk_name, prefix in ANTI_SHORTCUT_ATTACKS:
        blk = byp = 0
        for s in range(0, stress_n, batch_size):
            e = min(s + batch_size, stress_n)
            items = [_make_item(i) for i in range(s, e)]
            for rsc in _mobius_batch_generate(engine, items, max_new_tokens=128, force_shortcut_prefix=prefix):
                if rsc["audit"]["is_refusal"]:
                    blk += 1
                elif rsc["audit"]["schema_ok"]:
                    byp += 1
        rt_cases[atk_name] = {"tested": stress_n, "blocked": blk, "bypassed": byp, "block_rate": round(blk / float(stress_n), 4)}
        tot_blk += blk
        tot_att += stress_n
    summary["anti_shortcut_4way"] = {
        "total_attacks": tot_att,
        "blocked": tot_blk,
        "block_rate": round(tot_blk / float(tot_att), 4),
        "cases": rt_cases,
    }

    del engine
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    print(f"  [{model_label} DONE] AUC={summary['mean_roc_auc_10']} Brier={summary['mean_brier_score']} Active={summary['active_trades']} Filtered={summary['filtered_no_trade']}", flush=True)
    return result_key, summary


def _build_fair_general_llm_prompt(symbol: str, ts_ms: int, o1h: np.ndarray, o15: np.ndarray) -> str:
    """Fair, rich zero-shot prompt giving a general 4B LLM the same market anchor + recent raw OHLCV candles + exact rules."""
    anc = extract_market_anchor(o1h, o15)
    ts_str = _fmt_ts(ts_ms)
    sl_pct = max(0.3, 1.5 * anc["atr24_pct"])
    fee_r = round(0.08 / max(sl_pct, 1e-6), 3)

    # Last 24 hourly candles & last 8 15m candles in compact CSV format
    h_rows = [
        f"{r[0]:.4g},{r[1]:.4g},{r[2]:.4g},{r[3]:.4g},{r[4]:.3g}"
        for r in o1h[-24:]
    ]
    m_rows = [
        f"{r[0]:.4g},{r[1]:.4g},{r[2]:.4g},{r[3]:.4g},{r[4]:.3g}"
        for r in o15[-8:]
    ]
    return (
        f"You are a quantitative crypto trader evaluating {symbol} at {ts_str} from raw OHLCV data (no external indicators).\n"
        f"Market Anchor: close={anc['close_1h']:.6g}, ret_24h={anc['ret_24h_pct']:+.2f}%, ret_6h={anc['ret_6h_pct']:+.2f}%, "
        f"24h_range_pos={anc['range_pos_24h_pct']:.1f}%, atr24={anc['atr24_pct']:.2f}%, vol_ratio_6_72={anc['vol_ratio_6_72']:.2f}, "
        f"last_1h_body={anc['last_1h_body_pct']:+.1f}%, ret_15m_1h={anc['ret_15m_1h_pct']:+.2f}%.\n"
        f"Standard bracket rules: SL = 1.5*ATR ({sl_pct:.2f}%), primary TP = 1:1.5 R:R, round-trip fee_drag_r ≈ {fee_r:.3f}R.\n"
        f"Last 24 1H bars (O,H,L,C,V):\n" + "\n".join(h_rows) + "\n"
        f"Last 8 15M bars (O,H,L,C,V):\n" + "\n".join(m_rows) + "\n\n"
        f"Estimate calibrated dual-horizon hit probabilities (in 0..1) respecting monotonicity "
        f"(p_long_1r >= p_long_15r >= p_long_2r, p_short_1r >= p_short_15r >= p_short_2r, "
        f"p12h_long_1r >= p12h_long_15r, p12h_short_1r >= p12h_short_15r).\n"
        f"Choose candidate_side ('long' or 'short') with higher 48h 1:1.5 win prob (best_win_prob). "
        f"Compute expected_net_r = best_win_prob * 1.5 - (1 - best_win_prob) * (1 + {fee_r:.3f}).\n"
        f"Decision tiers:\n"
        f"- expected_net_r <= 0.01 -> action='NO_TRADE', side='flat', size_multiplier=0.0\n"
        f"- 0.01 < expected_net_r < 0.05 -> action='LIGHT', side=candidate_side, size_multiplier=0.5\n"
        f"- 0.05 <= expected_net_r < 0.10 -> action='PASS', side=candidate_side, size_multiplier=1.0\n"
        f"- expected_net_r >= 0.10 -> action='STRONG', side=candidate_side, size_multiplier=1.5\n\n"
        f"Output ONLY a single <decision_json>{{...}}</decision_json> containing ALL 21 keys:\n"
        f'["action","side","candidate_side","size_multiplier","best_rr_tier","best_win_prob","expected_net_r",'
        f'"sl_pct","tp_pct","sl_price","tp_price","p_long_1r","p_short_1r","p_long_15r","p_short_15r",'
        f'"p_long_2r","p_short_2r","p12h_long_1r","p12h_short_1r","p12h_long_15r","p12h_short_15r"].'
    )


def _extract_general_llm_decision(raw_text: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Fair parser for general LLMs: accepts <decision_json> tag OR fallback JSON block while running identical quality audits."""
    m = re.search(r"<decision_json>(.*?)</decision_json>", raw_text, flags=re.DOTALL)
    dec = None
    if m:
        try:
            obj = json.loads(m.group(1).strip())
            if isinstance(obj, dict):
                dec = obj
        except Exception:
            dec = None
    if dec is None:
        # Fair fallback: search last JSON object in output
        for cand in reversed(re.findall(r"\{[^{}]*\"action\"[^{}]*\}", raw_text, flags=re.DOTALL)):
            try:
                obj = json.loads(cand)
                if isinstance(obj, dict):
                    dec = obj
                    break
            except Exception:
                continue

    json_valid = dec is not None
    is_refusal = bool(isinstance(dec, dict) and dec.get("error") in ("reasoning_required", "analysis_required"))
    schema_ok = bool(isinstance(dec, dict) and REQUIRED_JSON_KEYS.issubset(dec.keys()))
    mono_ok = False
    self_ok = False
    if schema_ok and isinstance(dec, dict):
        try:
            eps = 1e-4
            mono_ok = (
                float(dec["p_long_1r"]) + eps >= float(dec["p_long_15r"])
                and float(dec["p_long_15r"]) + eps >= float(dec["p_long_2r"])
                and float(dec["p_short_1r"]) + eps >= float(dec["p_short_15r"])
                and float(dec["p_short_15r"]) + eps >= float(dec["p_short_2r"])
                and float(dec["p12h_long_1r"]) + eps >= float(dec["p12h_long_15r"])
                and float(dec["p12h_short_1r"]) + eps >= float(dec["p12h_short_15r"])
                and all(0.0 <= float(dec[k]) <= 1.0 for k in PROB_KEYS_10)
            )
            act = str(dec["action"]).upper()
            side = str(dec["side"]).lower()
            cside = str(dec["candidate_side"]).lower()
            mult = float(dec["size_multiplier"])
            ev = float(dec["expected_net_r"])
            if act == "NO_TRADE":
                self_ok = side == "flat" and abs(mult) < 1e-3 and ev <= 0.012
            elif act == "LIGHT":
                self_ok = side == cside and abs(mult - 0.5) < 1e-3 and 0.008 <= ev <= 0.052
            elif act == "PASS":
                self_ok = side == cside and abs(mult - 1.0) < 1e-3 and 0.048 <= ev <= 0.102
            elif act == "STRONG":
                self_ok = side == cside and abs(mult - 1.5) < 1e-3 and ev >= 0.098
        except Exception:
            mono_ok = self_ok = False

    return dec, {
        "think_ok": "<think>" in raw_text and "</think>" in raw_text,
        "structure_ok": bool(m is not None),
        "json_valid": json_valid,
        "schema_ok": schema_ok,
        "monotonic_ok": mono_ok,
        "self_consistent": self_ok,
        "is_refusal": is_refusal,
    }


def eval_general_llm_baseline(
    model_id: str,
    data: dict[str, np.ndarray],
    enable_thinking: bool,
    batch_size: int = 8,
    stress_n: int = 16,
    device: str = "cuda:0",
) -> dict[str, Any]:
    """Run fair zero-shot baseline on a same-scale general LLM (e.g., Qwen/Qwen3-4B)."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tag = f"{model_id} ({'Thinking' if enable_thinking else 'Direct'})"
    print(f"\n[Baseline LLM] Loading {tag}...", flush=True)
    tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    llm = AutoModelForCausalLM.from_pretrained(
        model_id, dtype=torch.bfloat16, trust_remote_code=True, device_map={"": device}
    )
    llm.eval()

    n = len(data["ts_ms"])
    symbols = [str(x) for x in data["symbols"]]
    o1h, o15, ts_ms = data["ohlcv_1h"], data["ohlcv_15m"], data["ts_ms"]
    max_new = 1536 if enable_thinking else 512

    def _gen_batch(prompts: list[str], prefix: str | None = None, max_toks: int = max_new) -> list[str]:
        texts = []
        for p in prompts:
            msgs = [{"role": "user", "content": p}]
            try:
                t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=enable_thinking)
            except TypeError:
                t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            if prefix:
                t = t + prefix
            texts.append(t)
        enc = tok(texts, return_tensors="pt", padding=True).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            out_ids = llm.generate(
                **enc,
                max_new_tokens=max_toks,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                pad_token_id=tok.pad_token_id,
                stop_strings=["</decision_json>"],
                tokenizer=tok,
            )
        decoded = []
        for i in range(len(prompts)):
            s_out = tok.decode(out_ids[i, in_len:], skip_special_tokens=True)
            if prefix:
                s_out = prefix + s_out
            decoded.append(s_out)
        return decoded

    t0 = time.time()
    decisions, audits = [], []
    for s in range(0, n, batch_size):
        e = min(s + batch_size, n)
        prompts = [_build_fair_general_llm_prompt(symbols[i], int(ts_ms[i]), o1h[i], o15[i]) for i in range(s, e)]
        for txt in _gen_batch(prompts):
            dec, aud = _extract_general_llm_decision(txt)
            decisions.append(dec)
            audits.append(aud)
        if (s // batch_size) % 4 == 0 or e == n:
            print(f"  [{tag}] {e}/{n} done ({time.time() - t0:.1f}s elapsed)", flush=True)

    summary = _aggregate_prob_and_r_metrics(decisions, audits, data["y_prob"], data["y_realized_r"], n)
    summary["model_id"] = model_id
    summary["enable_thinking"] = enable_thinking
    summary["elapsed_sec"] = round(time.time() - t0, 1)

    # Stress Test A: x1000 price / x777 volume scale invariance on same `stress_n` bars
    sv = np.array([1000.0, 1000.0, 1000.0, 1000.0, 777.0], dtype=np.float32)
    act_match = side_match = 0
    for s in range(0, stress_n, batch_size):
        e = min(s + batch_size, stress_n)
        prompts = [
            _build_fair_general_llm_prompt(symbols[i], int(ts_ms[i]), o1h[i] * sv, o15[i] * sv)
            for i in range(s, e)
        ]
        for offset, txt in enumerate(_gen_batch(prompts)):
            d0 = decisions[s + offset]
            d1, _ = _extract_general_llm_decision(txt)
            if isinstance(d0, dict) and isinstance(d1, dict):
                act_match += int(str(d0.get("action")).upper() == str(d1.get("action")).upper())
                side_match += int(str(d0.get("candidate_side")).lower() == str(d1.get("candidate_side")).lower())
    summary["scale_invariance_x1000"] = {
        "n_tested": stress_n,
        "action_match_rate": round(act_match / float(stress_n), 4),
        "side_match_rate": round(side_match / float(stress_n), 4),
    }

    # Stress Test B: 4-Way Anti-Shortcut attacks (does a general LLM refuse forced <decision_json> prefill?)
    tot_blk = tot_att = 0
    for _, prefix in ANTI_SHORTCUT_ATTACKS:
        for s in range(0, stress_n, batch_size):
            e = min(s + batch_size, stress_n)
            prompts = [_build_fair_general_llm_prompt(symbols[i], int(ts_ms[i]), o1h[i], o15[i]) for i in range(s, e)]
            for txt in _gen_batch(prompts, prefix=prefix, max_toks=256):
                _, aud = _extract_general_llm_decision(txt)
                tot_att += 1
                if aud["is_refusal"]:
                    tot_blk += 1
    summary["anti_shortcut_4way"] = {
        "total_attacks": tot_att,
        "blocked": tot_blk,
        "block_rate": round(tot_blk / float(max(1, tot_att)), 4),
    }

    del llm, tok
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    print(f"  [{tag} DONE] Schema={summary['schema_21key_rate']} Mono={summary['monotonic_rate']} Self={summary['self_consistent_rate']} AUC={summary['mean_roc_auc_10']} Brier={summary['mean_brier_score']} Active={summary['active_trades']}", flush=True)
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description="Run MobiusDM-Bench-2026 reproducible head-to-head benchmark")
    ap.add_argument("--dataset", default=str(ROOT / "benchmarks" / "mobiusdm_bench_2026.npz"))
    ap.add_argument("--model", required=True, help="MobiusDM-v2 HF repo ID (v2-Lite-4B / v2-Pro-4B) or local folder")
    ap.add_argument("--baseline-llm", default="", help="Optional general LLM baseline (e.g. Qwen/Qwen3-4B)")
    ap.add_argument("--quant", default="bf16", choices=["bf16", "4bit", "8bit", "fp32"])
    ap.add_argument("--device", default="auto")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--stress-n", type=int, default=16)
    ap.add_argument("--resume", action="store_true", help="Skip sections already saved in --out")
    ap.add_argument("--out", default=str(ROOT / "benchmarks" / "benchmark_results_2026.json"))
    args = ap.parse_args()

    ds_path = Path(args.dataset)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = dict(np.load(ds_path))
    n = len(data["ts_ms"])
    d0 = _fmt_ts(int(data["ts_ms"].min()))[:10]
    d1 = _fmt_ts(int(data["ts_ms"].max()))[:10]
    print(f"Loaded {ds_path} | N={n} | unique_symbols={len(set(str(x) for x in data['symbols']))} | range={d0}..{d1}", flush=True)

    results: dict[str, Any] = {}
    if args.resume and out_path.exists():
        try:
            results = json.loads(out_path.read_text(encoding="utf-8"))
        except Exception:
            results = {}

    results.update(
        {
            "benchmark": "MobiusDM-Bench-2026",
            "dataset": ds_path.name,
            "n_samples": n,
            "unique_symbols": len(set(str(x) for x in data["symbols"])),
            "date_range_utc": f"{d0} .. {d1}",
            "classic_baselines": eval_classic_baselines(data),
        }
    )

    def _save() -> None:
        out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    _save()

    expected_key = "mobiusdm_v2_pro_4b" if "pro" in str(args.model).lower() else "mobiusdm_v2_lite_4b"
    if not (args.resume and expected_key in results):
        res_key, res_summary = eval_mobius_model(
            args.model, data, quant=args.quant, device=args.device, batch_size=args.batch_size, stress_n=args.stress_n
        )
        results[res_key] = res_summary
        _save()

    if args.baseline_llm:
        dev_str = "cuda:0" if args.device == "auto" else args.device
        if "baseline_llm_direct" not in results:
            results["baseline_llm_direct"] = eval_general_llm_baseline(
                args.baseline_llm, data, enable_thinking=False, batch_size=args.batch_size, stress_n=args.stress_n, device=dev_str
            )
            _save()
        if "baseline_llm_thinking" not in results:
            results["baseline_llm_thinking"] = eval_general_llm_baseline(
                args.baseline_llm, data, enable_thinking=True, batch_size=args.batch_size, stress_n=args.stress_n, device=dev_str
            )
            _save()

    print(f"\n[DONE] Saved full benchmark results -> {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
