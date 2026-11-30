#!/usr/bin/env python3
"""Example 02: 1H Candle-Close Multi-Symbol Watchlist Research Bot (Discord / Feishu / Webhook).

Because MobiusDM-v2 Deep-Think takes ~34-35s per symbol on native BF16 GPUs, scanning 6-10
major pairs once per 1h candle close fits naturally into a disciplined 1-hour quant workflow.

Usage:
  python examples/02_hourly_watchlist_bot.py --symbols ETHUSDT,SOLUSDT,BNBUSDT --model MobiusQuant/MobiusDM-v2-Lite-4B --once
  python examples/02_hourly_watchlist_bot.py --symbols ETHUSDT,SOLUSDT --model ./weights/mobiusdm_v2_lite_unified_4b --webhook-url https://...
"""

from __future__ import annotations

import argparse
import time
from typing import Any

import httpx

from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, fetch_raw_ohlcv_bundle


def format_alert(res: dict[str, Any]) -> str:
    d = res.get("decision") or {}
    return (
        f"[MobiusDM {res['version_tag']}] {res['symbol']} ({res['timestamp_utc']})\n"
        f"Action: {d.get('action')} ({d.get('size_multiplier')}x) | Side: {d.get('side')} (cand={d.get('candidate_side')})\n"
        f"48h 1:1.5 WinProb: {float(d.get('best_win_prob', 0))*100:.2f}% | Expected Net R: {float(d.get('expected_net_r', 0)):+.4f}R\n"
        f"Bracket: SL={d.get('sl_price')} ({d.get('sl_pct')}%) | TP={d.get('tp_price')} ({d.get('tp_pct')}%)\n"
        f"Latency: {res.get('latency_sec')}s | Audit OK: {res.get('audit', {}).get('self_consistent')}"
    )


def send_webhook(url: str, text: str) -> None:
    """Supports Discord (`content`), Feishu (`msg_type=text`), and generic JSON webhooks."""
    if "feishu" in url or "larksuite" in url:
        payload: dict[str, Any] = {"msg_type": "text", "content": {"text": text}}
    elif "discord" in url:
        payload = {"content": text}
    else:
        payload = {"text": text}
    with httpx.Client(timeout=10.0) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()


def run_scan(engine: MobiusDMV2Engine, symbols: list[str], source: str, webhook_url: str | None, only_actionable: bool) -> None:
    for sym in symbols:
        bundle = fetch_raw_ohlcv_bundle(sym, source=source, include_btc=engine.use_btc, fallback_offline=True)
        x1h = candles_to_array(bundle["candles_1h"])
        x15 = candles_to_array(bundle["candles_15m"])
        b1h = candles_to_array(bundle["btc_candles_1h"]) if engine.use_btc and bundle["btc_candles_1h"] else None
        b15 = candles_to_array(bundle["btc_candles_15m"]) if engine.use_btc and bundle["btc_candles_15m"] else None

        res = engine.analyze(bundle["symbol"], x1h, x15, btc_1h=b1h, btc_15m=b15, timestamp_utc=bundle["timestamp_utc"])
        act = (res.get("decision") or {}).get("action", "NO_TRADE")
        msg = format_alert(res)
        print("-" * 72)
        print(msg)

        if webhook_url and (not only_actionable or act != "NO_TRADE"):
            try:
                send_webhook(webhook_url, msg)
                print("  -> Webhook delivered.")
            except Exception as exc:
                print(f"  -> Webhook failed: {exc}")


def main() -> int:
    ap = argparse.ArgumentParser(description="1H candle-close watchlist Deep-Think bot")
    ap.add_argument("--symbols", default="ETHUSDT,SOLUSDT,BNBUSDT,XRPUSDT")
    ap.add_argument("--source", choices=["binance", "okx", "offline"], default="binance")
    ap.add_argument("--model", default="MobiusQuant/MobiusDM-v2-Lite-4B")
    ap.add_argument("--quant", choices=["bf16", "fp16", "4bit", "8bit", "fp32"], default="bf16")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--webhook-url", default=None, help="Optional Discord / Feishu / Slack webhook URL")
    ap.add_argument("--only-actionable", action="store_true", help="Only push webhook when action != NO_TRADE")
    ap.add_argument("--interval-sec", type=int, default=3600, help="Loop interval in seconds (default 3600 = 1h)")
    ap.add_argument("--once", action="store_true", help="Run a single scan cycle and exit")
    args = ap.parse_args()

    symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()]
    engine = MobiusDMV2Engine.from_pretrained(args.model, device=args.device, quant=args.quant)

    while True:
        run_scan(engine, symbols, args.source, args.webhook_url, args.only_actionable)
        if args.once:
            break
        time.sleep(max(60, args.interval_sec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
