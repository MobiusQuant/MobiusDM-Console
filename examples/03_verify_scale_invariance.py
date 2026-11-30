#!/usr/bin/env python3
"""Example 03: Scientific Verification — x1000 Price & x777 Volume Scale Invariance Proof.

Demonstrates directly on real MobiusDM-v2 weights that decisions depend purely on scale-invariant
raw OHLCV candle geometry rather than memorizing absolute coin price levels.

Usage:
  python examples/03_verify_scale_invariance.py --model MobiusQuant/MobiusDM-v2-Lite-4B
  python examples/03_verify_scale_invariance.py --model ./weights/mobiusdm_v2_lite_unified_4b
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, fetch_raw_ohlcv_bundle
from mobiusdm_console.patching import normalize_raw_ohlcv_stream


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify x1000 price & x777 volume scale invariance")
    ap.add_argument("--symbol", default="ETHUSDT")
    ap.add_argument("--source", choices=["binance", "okx", "offline"], default="binance")
    ap.add_argument("--model", default="MobiusQuant/MobiusDM-v2-Lite-4B")
    ap.add_argument("--quant", choices=["bf16", "fp16", "4bit", "8bit", "fp32"], default="bf16")
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    engine = MobiusDMV2Engine.from_pretrained(args.model, device=args.device, quant=args.quant)
    bundle = fetch_raw_ohlcv_bundle(args.symbol, source=args.source, include_btc=engine.use_btc, fallback_offline=True)
    x1h = candles_to_array(bundle["candles_1h"])
    x15 = candles_to_array(bundle["candles_15m"])
    b1h = candles_to_array(bundle["btc_candles_1h"]) if engine.use_btc and bundle["btc_candles_1h"] else None
    b15 = candles_to_array(bundle["btc_candles_15m"]) if engine.use_btc and bundle["btc_candles_15m"] else None

    sv = np.array([1000.0, 1000.0, 1000.0, 1000.0, 777.0], dtype=np.float32)
    ch0, a0 = normalize_raw_ohlcv_stream(x1h)
    ch1, a1 = normalize_raw_ohlcv_stream(x1h * sv)
    print(f"[1] Normalized Raw-OHLCV Tensor Max Abs Diff (x1000 px, x777 vol): {float(np.max(np.abs(ch0 - ch1))):.2e}")
    print(f"[2] Raw ATR24% Abs Diff: {abs(a0 - a1):.2e}")

    res = engine.verify_scale_invariance(
        bundle["symbol"], x1h, x15, btc_1h=b1h, btc_15m=b15, timestamp_utc=bundle["timestamp_utc"]
    )
    print("[3] End-to-End Multimodal Decision Comparison:")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    assert res["candidate_side_match"], "Candidate side changed under x1000 scaling!"
    print("\nPASS: Scale invariance verified cleanly on real model weights.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
