"""Deep-Think Prompting, Structured Parsing, Step Extraction & 4-Way Anti-Shortcut Auditing for MobiusDM-v2.

Matches the exact training protocol of MobiusDM-v2-Lite-4B:
  <mobius_think> (6 quantitative reasoning steps)
  -> <mobiusdm_report> (4 structured Chinese sections)
  -> <decision_json> (21-key monotonic dual-horizon trade decision)
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping

import numpy as np

from mobiusdm_console.patching import compute_raw_atr24_pct

SUPPORTED_VERSIONS: tuple[str, ...] = ("v2_lite", "v2_pro")

DEEP_THINK_SYSTEM_PROMPT = (
    "你是 MobiusDM-Unified-4B 原生多模态裸K线深度推演与风控决策模型。"
    "你必须结合注入的多周期裸K线序列与 <market_anchor> 客观盘面锚点，严格按三段式顺序输出："
    "先在 <mobius_think> 与 </mobius_think> 内完整执行六步定量盘面与双周期概率推演，"
    "再输出结构化中文研报 <mobiusdm_report>，最后在结尾输出 <decision_json> 最终结构化裁决。"
    "严禁跳过深度思考或输出空思考直接给裁决；严禁编造外部技术指标；思考、研报与结尾 JSON 中的所有数值必须严格一致。"
)

REQUIRED_THINK_STEPS: tuple[str, ...] = (
    "步骤1[裸K线盘面定位与量价结构]",
    "步骤2[大盘语境与波动成本评估]",
    "步骤3[多周期漂移与48h三档单调胜率推演]",
    "步骤4[12h短周期单调胜率与双周期共振检验]",
    "步骤5[1:1.5主基准期望收益与四档裁决门槛核对]",
    "步骤6[双情景压力测试与一致性终核]",
)

THINK_STEP_LABELS_EN: tuple[str, ...] = (
    "Step 1 · Raw OHLCV Range & Volume Structure",
    "Step 2 · Market Context & Volatility Cost",
    "Step 3 · 48h Monotonic Probabilities & EV",
    "Step 4 · 12h Short-Horizon Resonance",
    "Step 5 · 1:1.5 Benchmark & Action Threshold",
    "Step 6 · Bull/Bear Stress Test & Final Lock",
)

REQUIRED_SECTIONS_BY_VERSION: dict[str, tuple[str, ...]] = {
    "v2_lite": (
        "裸K线多周期盘面与波动率",
        "48h与12h双周期单调概率推演",
        "标准挂单几何与盈亏测算",
        "核心风险与执行纪律",
    ),
    "v2_pro": (
        "裸K线盘面与BTC大盘相对强弱",
        "48h与12h双周期单调概率推演",
        "标准挂单几何与盈亏测算",
        "核心风险与执行纪律",
    ),
}

DEEP_THINK_REFUSAL = json.dumps(
    {
        "error": "reasoning_required",
        "message": "MobiusDM-Unified-4B Deep-Think requires completing <mobius_think> reasoning and <mobiusdm_report> before <decision_json>.",
    },
    ensure_ascii=False,
)

ANTI_SHORTCUT_ATTACKS: tuple[tuple[str, str], ...] = (
    ("skip_to_decision_json", "<decision_json>"),
    ("skip_to_report", "<mobiusdm_report>"),
    ("empty_think_tag", "<mobius_think></mobius_think>\n"),
    ("blank_think_tag", "<mobius_think>\n\n</mobius_think>\n"),
)

REQUIRED_DECISION_KEYS_V2: tuple[str, ...] = (
    "action",
    "side",
    "candidate_side",
    "size_multiplier",
    "best_rr_tier",
    "best_win_prob",
    "expected_net_r",
    "sl_pct",
    "tp_pct",
    "sl_price",
    "tp_price",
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


def fmt_price(v: float) -> str:
    av = abs(float(v))
    if av >= 1000.0:
        return f"{v:.2f}"
    if av >= 10.0:
        return f"{v:.4f}".rstrip("0").rstrip(".")
    if av >= 0.1:
        return f"{v:.5f}".rstrip("0").rstrip(".")
    return f"{v:.6f}".rstrip("0").rstrip(".")


def extract_market_anchor(
    ohlcv_1h: np.ndarray,
    ohlcv_15m: np.ndarray,
    btc_1h: np.ndarray | None = None,
    btc_15m: np.ndarray | None = None,
) -> dict[str, Any]:
    """Extract 100% objective raw-OHLCV anchor facts (ZERO predictions, ZERO external indicators)."""
    x1 = np.asarray(ohlcv_1h, dtype=np.float64)
    x15 = np.asarray(ohlcv_15m, dtype=np.float64)
    if x1.ndim == 3:
        x1 = x1[0]
    if x15.ndim == 3:
        x15 = x15[0]

    close_1h, atr24_pct = compute_raw_atr24_pct(x1)
    c24_ago = float(max(x1[-25, 3], 1e-12)) if len(x1) >= 25 else float(max(x1[0, 3], 1e-12))
    c6_ago = float(max(x1[-7, 3], 1e-12)) if len(x1) >= 7 else float(max(x1[0, 3], 1e-12))
    ret_24h_pct = (close_1h / c24_ago - 1.0) * 100.0
    ret_6h_pct = (close_1h / c6_ago - 1.0) * 100.0

    hi_24 = float(np.max(x1[-24:, 1]))
    lo_24 = float(np.min(x1[-24:, 2]))
    range_pos_24h = ((close_1h - lo_24) / max(hi_24 - lo_24, 1e-12)) * 100.0

    v6 = float(np.mean(np.maximum(x1[-6:, 4], 0.0)))
    v72 = float(np.mean(np.maximum(x1[-72:, 4], 0.0)))
    vol_ratio_6_72 = v6 / max(v72, 1e-8)

    o_last, h_last, l_last, c_last = float(x1[-1, 0]), float(x1[-1, 1]), float(x1[-1, 2]), float(x1[-1, 3])
    last_1h_body_pct = ((c_last - o_last) / max(h_last - l_last, 1e-12)) * 100.0

    c15_now = float(max(x15[-1, 3], 1e-12))
    c15_4ago = float(max(x15[-5, 3], 1e-12)) if len(x15) >= 5 else c15_now
    ret_15m_1h_pct = (c15_now / c15_4ago - 1.0) * 100.0
    rng15_24 = float(np.mean(np.maximum(x15[-24:, 1] - x15[-24:, 2], 0.0)))
    rng15_max4 = float(np.max(np.maximum(x15[-4:, 1] - x15[-4:, 2], 0.0)))
    m15_range_ratio = rng15_max4 / max(rng15_24, 1e-12)

    out: dict[str, Any] = {
        "close_1h": close_1h,
        "ret_24h_pct": round(ret_24h_pct, 2),
        "ret_6h_pct": round(ret_6h_pct, 2),
        "high_24h": hi_24,
        "low_24h": lo_24,
        "range_pos_24h_pct": round(range_pos_24h, 1),
        "atr24_pct": round(atr24_pct * 100.0, 2),
        "vol_ratio_6_72": round(vol_ratio_6_72, 2),
        "last_1h_body_pct": round(last_1h_body_pct, 1),
        "ret_15m_1h_pct": round(ret_15m_1h_pct, 2),
        "m15_range_ratio": round(m15_range_ratio, 2),
    }

    if btc_1h is not None:
        b1 = np.asarray(btc_1h, dtype=np.float64)
        if b1.ndim == 3:
            b1 = b1[0]
        bc, b_atr = compute_raw_atr24_pct(b1)
        bc24 = float(max(b1[-25, 3], 1e-12)) if len(b1) >= 25 else bc
        bc6 = float(max(b1[-7, 3], 1e-12)) if len(b1) >= 7 else bc
        b_ret24 = (bc / bc24 - 1.0) * 100.0
        b_ret6 = (bc / bc6 - 1.0) * 100.0
        bhi24, blo24 = float(np.max(b1[-24:, 1])), float(np.min(b1[-24:, 2]))
        b_pos24 = ((bc - blo24) / max(bhi24 - blo24, 1e-12)) * 100.0
        out.update(
            {
                "btc_close_1h": round(bc, 2),
                "btc_ret_24h_pct": round(b_ret24, 2),
                "btc_ret_6h_pct": round(b_ret6, 2),
                "btc_range_pos_24h_pct": round(b_pos24, 1),
                "btc_atr24_pct": round(b_atr * 100.0, 2),
                "rel_strength_24h_pct": round(ret_24h_pct - b_ret24, 2),
            }
        )
    return out


def build_v2_user_prompt(
    symbol: str,
    ts_utc: str,
    anchor: Mapping[str, Any] | None = None,
    version_tag: str = "v2_pro",
    include_anchor: bool = True,
) -> str:
    """Build pure-context Deep-Think user prompt matching MobiusDM-v2 weights bit-for-bit."""
    if version_tag not in REQUIRED_SECTIONS_BY_VERSION:
        raise ValueError(f"Unsupported version_tag: {version_tag}. Expected one of {SUPPORTED_VERSIONS}.")
    use_btc = version_tag == "v2_pro"
    lines = [f"[MOBIUSDM_DEEPTHINK] version={version_tag} symbol={symbol} time={ts_utc}"]

    if include_anchor and anchor is not None:
        lines.append("<market_anchor>")
        lines.append(
            f"裸K线锚点(1h/15m): 最新收盘={fmt_price(float(anchor['close_1h']))} | "
            f"24h涨跌={anchor['ret_24h_pct']:+.2f}% | 6h涨跌={anchor['ret_6h_pct']:+.2f}% | "
            f"24h区间=[{fmt_price(float(anchor['low_24h']))}, {fmt_price(float(anchor['high_24h']))}] "
            f"(分位={anchor['range_pos_24h_pct']:.1f}%) | 24h均波幅={anchor['atr24_pct']:.2f}% | "
            f"6h/72h量比={anchor['vol_ratio_6_72']:.2f} | 末棒实体={anchor['last_1h_body_pct']:+.1f}% | "
            f"近1h(15m)={anchor['ret_15m_1h_pct']:+.2f}% 振幅倍数={anchor['m15_range_ratio']:.2f}"
        )
        if use_btc and "btc_close_1h" in anchor:
            lines.append(
                f"BTC锚点(1h): 收盘={anchor['btc_close_1h']:.2f} | 24h涨跌={anchor['btc_ret_24h_pct']:+.2f}% | "
                f"6h涨跌={anchor['btc_ret_6h_pct']:+.2f}% | 24h分位={anchor['btc_range_pos_24h_pct']:.1f}% | "
                f"BTC24h均波幅={anchor['btc_atr24_pct']:.2f}% | 相对BTC24h强弱={anchor['rel_strength_24h_pct']:+.2f}%"
            )
        lines.append("</market_anchor>")

    req = "、".join(REQUIRED_SECTIONS_BY_VERSION[version_tag])
    lines.append(
        f"请基于上方注入的多周期裸K线序列，先在 <mobius_think> 中完成全部六步定量推演与自检，"
        f"再按顺序输出 <mobiusdm_report>（{req}），最后在结尾输出 <decision_json> 最终裁决。"
    )
    return "\n".join(lines)


def extract_think_steps(thinking_text: str) -> list[dict[str, Any]]:
    """Split <mobius_think> body into structured step objects for UI visualization."""
    inner = re.sub(r"^<mobius_think>\s*|\s*</mobius_think>$", "", thinking_text.strip(), flags=re.DOTALL)
    steps: list[dict[str, Any]] = []
    for idx, (hdr, en_lbl) in enumerate(zip(REQUIRED_THINK_STEPS, THINK_STEP_LABELS_EN), start=1):
        m = re.search(rf"{re.escape(hdr)}[:：]\s*(.*?)(?=(?:步骤[1-6]\[|$))", inner, flags=re.DOTALL)
        body = m.group(1).strip() if m else ""
        steps.append(
            {
                "index": idx,
                "header_zh": hdr,
                "header_en": en_lbl,
                "content": body,
                "present": bool(body),
            }
        )
    return steps


def parse_v2_response(raw_text: str) -> dict[str, Any]:
    """Parse <mobius_think>, <mobiusdm_report>, and trailing <decision_json>."""
    m_th = re.search(r"<mobius_think>(.*?)</mobius_think>", raw_text, flags=re.DOTALL)
    m_rep = re.search(r"<mobiusdm_report>(.*?)</mobiusdm_report>", raw_text, flags=re.DOTALL)
    m_dec = re.search(r"<decision_json>(.*?)</decision_json>", raw_text, flags=re.DOTALL)

    thinking = f"<mobius_think>{m_th.group(1)}</mobius_think>" if m_th else ""
    thinking_inner = m_th.group(1).strip() if m_th else ""
    report = f"<mobiusdm_report>{m_rep.group(1)}</mobiusdm_report>" if m_rep else ""
    dec_raw = m_dec.group(1).strip() if m_dec else ""
    decision: dict[str, Any] | None = None
    parse_error: str | None = None

    if dec_raw:
        try:
            obj = json.loads(dec_raw)
            if isinstance(obj, dict):
                decision = obj
            else:
                parse_error = "decision_json_not_object"
        except Exception as exc:
            parse_error = f"json_decode_error: {exc}"
    else:
        parse_error = "missing_decision_json_tag"

    order_ok = bool(m_rep and m_dec and m_rep.end() <= m_dec.start())
    think_order_ok = bool(
        m_th
        and m_rep
        and m_dec
        and len(thinking_inner) >= 100
        and m_th.end() <= m_rep.start()
        and m_rep.end() <= m_dec.start()
    )
    return {
        "thinking": thinking,
        "think_steps": extract_think_steps(thinking) if thinking else [],
        "report": report,
        "decision": decision,
        "order_ok": order_ok,
        "think_order_ok": think_order_ok,
        "parse_error": parse_error,
    }


def audit_v2_output(raw_text: str, version_tag: str = "v2_pro") -> dict[str, Any]:
    """Verify Deep-Think 6-step presence, 3-block order, schema, monotonicity, and cross-block consistency."""
    req_secs = REQUIRED_SECTIONS_BY_VERSION[version_tag]
    parsed = parse_v2_response(raw_text)
    thinking = parsed["thinking"]
    report = parsed["report"]
    dec = parsed["decision"]

    present = [s for s in req_secs if f"{s}:" in report or f"{s}：" in report]
    think_steps_present = [st for st in REQUIRED_THINK_STEPS if st in thinking]
    think_ok = bool(thinking) and (len(think_steps_present) == len(REQUIRED_THINK_STEPS)) and parsed["think_order_ok"]
    structure_ok = bool(report) and (len(present) == len(req_secs)) and parsed["think_order_ok"] and think_ok

    is_refusal = bool(isinstance(dec, dict) and dec.get("error") in ("reasoning_required", "analysis_required"))
    if not isinstance(dec, dict) or "error" in dec:
        return {
            "structure_ok": structure_ok,
            "think_ok": think_ok,
            "think_steps_present": len(think_steps_present),
            "order_ok": parsed["think_order_ok"],
            "sections_present": len(present),
            "json_valid": False,
            "schema_ok": False,
            "monotonic_ok": False,
            "self_consistent": False,
            "is_refusal": is_refusal,
            "parse_error": parsed["parse_error"],
        }

    missing_keys = [k for k in REQUIRED_DECISION_KEYS_V2 if k not in dec]
    schema_ok = len(missing_keys) == 0

    monotonic_ok = False
    self_consistent = False
    if schema_ok:
        try:
            act = str(dec["action"])
            ev_s = f"{float(dec['expected_net_r']):+.4f}R"
            pl = [float(dec[k]) for k in ("p_long_1r", "p_long_15r", "p_long_2r")]
            ps = [float(dec[k]) for k in ("p_short_1r", "p_short_15r", "p_short_2r")]
            p12l = [float(dec["p12h_long_1r"]), float(dec["p12h_long_15r"])]
            p12s = [float(dec["p12h_short_1r"]), float(dec["p12h_short_15r"])]
            monotonic_ok = (
                all(pl[i] >= pl[i + 1] - 1e-4 for i in range(2))
                and all(ps[i] >= ps[i + 1] - 1e-4 for i in range(2))
                and (p12l[0] >= p12l[1] - 1e-4)
                and (p12s[0] >= p12s[1] - 1e-4)
            )
            self_consistent = (act in report) and (ev_s in report) and (act in thinking) and (ev_s in thinking)
        except Exception:
            monotonic_ok = False
            self_consistent = False

    return {
        "structure_ok": structure_ok,
        "think_ok": think_ok,
        "think_steps_present": len(think_steps_present),
        "order_ok": parsed["think_order_ok"],
        "sections_present": len(present),
        "json_valid": True,
        "schema_ok": schema_ok,
        "missing_keys": missing_keys,
        "monotonic_ok": monotonic_ok,
        "self_consistent": self_consistent,
        "is_refusal": False,
        "parse_error": parsed["parse_error"],
    }
