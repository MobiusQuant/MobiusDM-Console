#!/usr/bin/env python3
"""Example 01: Live Raw-OHLCV Deep-Think Analysis via Binance/OKX Public API (Zero API Key).

Usage:
  # Live inference with Hugging Face weights (auto-downloaded on first run):
  python examples/01_python_sdk_live_binance.py --symbol ETHUSDT --model MobiusQuant/MobiusDM-v2-Lite-4B --quant bf16 --stream

  # Low-VRAM 4-bit NF4 (~4.4 GB VRAM) or local checkpoint directory:
  python examples/01_python_sdk_live_binance.py --symbol SOLUSDT --model ./weights/mobiusdm_v2_lite_unified_4b --quant 4bit --stream
"""

from __future__ import annotations

import argparse
import sys

from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, fetch_raw_ohlcv_bundle


def main() -> int:
    ap = argparse.ArgumentParser(description="Live raw-OHLCV Deep-Think inference example")
    ap.add_argument("--symbol", default="ETHUSDT")
    ap.add_argument("--source", choices=["binance", "okx", "offline"], default="binance")
    ap.add_argument("--model", default="MobiusQuant/MobiusDM-v2-Lite-4B")
    ap.add_argument("--quant", choices=["bf16", "fp16", "4bit", "8bit", "fp32"], default="bf16")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--stream", action="store_true", help="Stream <mobius_think> tokens live")
    args = ap.parse_args()

    engine = MobiusDMV2Engine.from_pretrained(args.model, device=args.device, quant=args.quant)
    bundle = fetch_raw_ohlcv_bundle(args.symbol, source=args.source, include_btc=engine.use_btc, fallback_offline=True)
    x1h = candles_to_array(bundle["candles_1h"])
    x15 = candles_to_array(bundle["candles_15m"])
    b1h = candles_to_array(bundle["btc_candles_1h"]) if engine.use_btc and bundle["btc_candles_1h"] else None
    b15 = candles_to_array(bundle["btc_candles_15m"]) if engine.use_btc and bundle["btc_candles_15m"] else None

    print(f"=== MobiusDM Console | {bundle['symbol']} | source={bundle['source_used']} | ts={bundle['timestamp_utc']} ===\n")

    if args.stream:
        res = None
        for ev in engine.stream_analyze(bundle["symbol"], x1h, x15, btc_1h=b1h, btc_15m=b15, timestamp_utc=bundle["timestamp_utc"]):
            if ev["event"] == "delta":
                sys.stdout.write(ev["delta"])
                sys.stdout.flush()
            elif ev["event"] == "done":
                res = ev["result"]
        print("\n")
    else:
        res = engine.analyze(bundle["symbol"], x1h, x15, btc_1h=b1h, btc_15m=b15, timestamp_utc=bundle["timestamp_utc"])
        print(res["raw_text"])

    if res and res["decision"]:
        d = res["decision"]
        print(
            f"\n[VERDICT] action={d['action']} ({d['size_multiplier']}x) | side={d['side']} "
            f"| best_win_prob={d['best_win_prob']*100:.2f}% | expected_net_r={d['expected_net_r']:+.4f}R "
            f"| SL={d['sl_price']} TP={d['tp_price']} | latency={res['latency_sec']}s"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
