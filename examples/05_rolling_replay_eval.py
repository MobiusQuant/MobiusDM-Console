#!/usr/bin/env python3
"""Example 05: Strict Causal Rolling Historical Replay & Bracket Evaluation.

Demonstrates how to evaluate real MobiusDM-v2 weights on historical raw OHLCV windows with ZERO lookahead:
  - Slices strictly past 256 bars [t-255 .. t]
  - Verifies 6-step <mobius_think>, monotonicity, and 3-block consistency
  - Evaluates the 48-hour 1:1.5 bracket outcome on subsequent unseen bars [t+1 .. t+48]
  - Compares Active trades (`LIGHT`/`PASS`/`STRONG`) vs filtered `NO_TRADE` bars

Usage:
  python examples/05_rolling_replay_eval.py --steps 8 --model MobiusQuant/MobiusDM-v2-Lite-4B
  python examples/05_rolling_replay_eval.py --steps 8 --model ./weights/mobiusdm_v2_lite_unified_4b
"""

from __future__ import annotations

import argparse
import datetime as _dt

import numpy as np

from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, generate_offline_candles
from mobiusdm_console.patching import WIN_LEN


def simulate_48h_bracket_r(future_1h: np.ndarray, side: str, entry: float, sl: float, tp: float, fee_r: float = 0.04) -> float:
    """First-touch conservative 48h bracket outcome (stop-loss wins ties inside same bar)."""
    for bar in future_1h[:48]:
        hi, lo = float(bar[1]), float(bar[2])
        if side == "long":
            if lo <= sl:
                return -(1.0 + fee_r)
            if hi >= tp:
                return 1.5 - fee_r
        else:
            if hi >= sl:
                return -(1.0 + fee_r)
            if lo <= tp:
                return 1.5 - fee_r
    last_c = float(future_1h[min(47, len(future_1h) - 1), 3])
    risk = max(abs(entry - sl), 1e-12)
    raw_r = ((last_c - entry) / risk) if side == "long" else ((entry - last_c) / risk)
    return float(np.clip(raw_r, -1.0, 1.5)) - fee_r


def main() -> int:
    ap = argparse.ArgumentParser(description="Causal rolling replay evaluation for MobiusDM-v2")
    ap.add_argument("--symbol", default="ETHUSDT")
    ap.add_argument("--steps", type=int, default=8, help="Number of rolling 12h checkpoints to evaluate")
    ap.add_argument("--model", default="MobiusQuant/MobiusDM-v2-Lite-4B")
    ap.add_argument("--quant", choices=["bf16", "fp16", "4bit", "8bit", "fp32"], default="bf16")
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    engine = MobiusDMV2Engine.from_pretrained(args.model, device=args.device, quant=args.quant)

    total_1h = WIN_LEN + args.steps * 12 + 60
    c1h_all = generate_offline_candles(args.symbol, interval="1h", limit=total_1h)
    c15_all = generate_offline_candles(args.symbol, interval="15m", limit=total_1h * 4)
    b1h_all = generate_offline_candles("BTCUSDT", interval="1h", limit=total_1h) if engine.use_btc else None
    b15_all = generate_offline_candles("BTCUSDT", interval="15m", limit=total_1h * 4) if engine.use_btc else None

    arr1h = np.array([[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in c1h_all], dtype=np.float32)
    arr15 = np.array([[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in c15_all], dtype=np.float32)
    barr1h = np.array([[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in b1h_all], dtype=np.float32) if b1h_all else None
    barr15 = np.array([[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in b15_all], dtype=np.float32) if b15_all else None

    active_r: list[float] = []
    filtered_r: list[float] = []
    ok_audit = 0

    for k in range(args.steps):
        idx_1h = WIN_LEN + k * 12
        idx_15 = idx_1h * 4
        ts_str = _dt.datetime.fromtimestamp(int(c1h_all[idx_1h - 1]["time"]), tz=_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        w1h = candles_to_array(arr1h[idx_1h - WIN_LEN : idx_1h])
        w15 = candles_to_array(arr15[idx_15 - WIN_LEN : idx_15])
        wb1h = candles_to_array(barr1h[idx_1h - WIN_LEN : idx_1h]) if barr1h is not None else None
        wb15 = candles_to_array(barr15[idx_15 - WIN_LEN : idx_15]) if barr15 is not None else None

        res = engine.analyze(args.symbol, w1h, w15, btc_1h=wb1h, btc_15m=wb15, timestamp_utc=ts_str)
        a = res["audit"]
        d = res["decision"] or {}
        if a["think_ok"] and a["monotonic_ok"] and a["self_consistent"]:
            ok_audit += 1

        entry = float(w1h[-1, 3])
        r_real = simulate_48h_bracket_r(
            arr1h[idx_1h : idx_1h + 48],
            side=str(d.get("candidate_side", "long")),
            entry=entry,
            sl=float(d["sl_price"]),
            tp=float(d["tp_price"]),
        )
        act = str(d.get("action", "NO_TRADE"))
        if act == "NO_TRADE":
            filtered_r.append(r_real)
        else:
            active_r.append(r_real)

        print(
            f"  [{k+1:2d}/{args.steps}] {ts_str} | action={act:8s} cand={str(d.get('candidate_side')):5s} "
            f"| pred_ev={float(d.get('expected_net_r', 0)):+.4f}R | realized_48h={r_real:+.3f}R | audit_ok={a['self_consistent']}"
        )

    print("\n=== Rolling Replay Summary ===")
    print(f"Audit pass rate (think + monotonic + self-consistent): {ok_audit}/{args.steps} ({ok_audit/args.steps*100:.1f}%)")
    if active_r:
        print(f"Active trades (n={len(active_r)}): mean={np.mean(active_r):+.4f}R, win_rate={np.mean(np.array(active_r) > 0)*100:.1f}%")
    if filtered_r:
        print(f"Filtered NO_TRADE (n={len(filtered_r)}): mean={np.mean(filtered_r):+.4f}R")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
