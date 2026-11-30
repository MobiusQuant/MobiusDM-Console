"""Zero-API-Key Raw OHLCV Market Data Fetcher (Binance / OKX Public REST + Offline Replay).

Returns strictly raw [open, high, low, close, volume] candles and UTC timestamps — ZERO external indicators.
"""

from __future__ import annotations

import datetime as _dt
import time
from typing import Any

import httpx
import numpy as np

from mobiusdm_console.patching import WIN_LEN

POPULAR_SYMBOLS: tuple[str, ...] = (
    "ETHUSDT",
    "BTCUSDT",
    "SOLUSDT",
    "BNBUSDT",
    "XRPUSDT",
    "DOGEUSDT",
    "ADAUSDT",
    "AVAXUSDT",
)

_OFFLINE_SEEDS: dict[str, tuple[int, float, float]] = {
    "BTCUSDT": (202601, 88400.0, 0.0055),
    "ETHUSDT": (202602, 3120.0, 0.0085),
    "SOLUSDT": (202603, 178.0, 0.0115),
    "BNBUSDT": (202604, 645.0, 0.0068),
    "XRPUSDT": (202605, 2.35, 0.0105),
    "DOGEUSDT": (202606, 0.245, 0.0130),
    "ADAUSDT": (202607, 0.78, 0.0102),
    "AVAXUSDT": (202608, 34.5, 0.0112),
}


def normalize_symbol(symbol: str) -> str:
    s = symbol.strip().upper().replace("-", "").replace("/", "").replace("_", "")
    if not s.endswith("USDT") and not s.endswith("USDC") and not s.endswith("USD"):
        s = s + "USDT"
    return s


def _to_okx_inst_id(symbol: str) -> str:
    s = normalize_symbol(symbol)
    if s.endswith("USDT"):
        return f"{s[:-4]}-USDT-SWAP"
    return f"{s[:-3]}-USD-SWAP"


def generate_offline_candles(symbol: str, interval: str = "1h", limit: int = 280) -> list[dict[str, Any]]:
    """Deterministic realistic raw OHLCV stream for offline/firewall-safe demo & testing."""
    sym = normalize_symbol(symbol)
    seed, base_px, vol = _OFFLINE_SEEDS.get(sym, (sum(ord(c) for c in sym) * 97, 100.0, 0.009))
    step_sec = 3600 if interval == "1h" else 900
    seed_eff = seed + (17 if interval == "1h" else 91)
    rng = np.random.default_rng(seed_eff)

    n = max(int(limit), WIN_LEN)
    drift = np.linspace(0.0, 0.0005 if (seed % 2 == 0) else -0.0003, n)
    shocks = rng.normal(0.0, vol * (0.55 if interval == "15m" else 1.0), size=n)
    # Add mild regime volatility clustering purely on price returns
    regime = 1.0 + 0.35 * np.sin(np.linspace(0.0, 5.2, n))
    log_rets = drift + shocks * regime
    closes = base_px * np.exp(np.cumsum(log_rets))
    opens = np.concatenate([[base_px], closes[:-1]])
    wick_up = np.abs(rng.normal(0.0, vol * 0.45, size=n))
    wick_dn = np.abs(rng.normal(0.0, vol * 0.45, size=n))
    highs = np.maximum(opens, closes) * (1.0 + wick_up)
    lows = np.minimum(opens, closes) * np.maximum(0.5, 1.0 - wick_dn)
    vols = np.abs(rng.lognormal(mean=6.2, sigma=0.55, size=n)) * (1.0 + 2.5 * np.abs(log_rets) / max(vol, 1e-4))

    now_sec = int(time.time() // step_sec) * step_sec
    start_sec = now_sec - (n - 1) * step_sec
    out = []
    for i in range(n):
        out.append(
            {
                "time": int(start_sec + i * step_sec),
                "open": round(float(opens[i]), 6),
                "high": round(float(highs[i]), 6),
                "low": round(float(lows[i]), 6),
                "close": round(float(closes[i]), 6),
                "volume": round(float(vols[i]), 3),
            }
        )
    return out


def _fetch_binance_klines(symbol: str, interval: str, limit: int, timeout: float = 8.0) -> list[dict[str, Any]]:
    sym = normalize_symbol(symbol)
    urls = [
        f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval={interval}&limit={limit}",
        f"https://api.binance.com/api/v3/klines?symbol={sym}&interval={interval}&limit={limit}",
    ]
    last_err: Exception | None = None
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        for url in urls:
            try:
                r = client.get(url)
                r.raise_for_status()
                rows = r.json()
                if isinstance(rows, list) and len(rows) >= WIN_LEN:
                    return [
                        {
                            "time": int(row[0]) // 1000,
                            "open": float(row[1]),
                            "high": float(row[2]),
                            "low": float(row[3]),
                            "close": float(row[4]),
                            "volume": float(row[5]),
                        }
                        for row in rows
                    ]
            except Exception as exc:
                last_err = exc
    raise RuntimeError(f"Binance public klines unavailable for {sym} ({interval}): {last_err}")


def _fetch_okx_klines(symbol: str, interval: str, limit: int, timeout: float = 8.0) -> list[dict[str, Any]]:
    inst_id = _to_okx_inst_id(symbol)
    bar = "1H" if interval == "1h" else "15m"
    url = f"https://www.okx.com/api/v5/market/candles?instId={inst_id}&bar={bar}&limit={min(limit, 300)}"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        body = r.json()
        rows = body.get("data") or []
        if len(rows) < WIN_LEN:
            raise RuntimeError(f"OKX returned only {len(rows)} bars for {inst_id} ({bar})")
        # OKX returns newest-first -> reverse to chronological order
        rows = list(reversed(rows))
        return [
            {
                "time": int(row[0]) // 1000,
                "open": float(row[1]),
                "high": float(row[2]),
                "low": float(row[3]),
                "close": float(row[4]),
                "volume": float(row[5]),
            }
            for row in rows
        ]


def fetch_raw_ohlcv_bundle(
    symbol: str,
    source: str = "binance",
    include_btc: bool = True,
    limit: int = 280,
    fallback_offline: bool = True,
) -> dict[str, Any]:
    """Fetch paired 1h + 15m raw OHLCV (and optional BTC context) from public exchange API or offline replay."""
    sym = normalize_symbol(symbol)
    src = source.lower().strip()
    actual_source = src
    fallback_reason: str | None = None

    def _get(s: str, itv: str) -> list[dict[str, Any]]:
        if src == "offline":
            return generate_offline_candles(s, interval=itv, limit=limit)
        if src == "okx":
            return _fetch_okx_klines(s, itv, limit)
        # Default: try Binance, then OKX
        try:
            return _fetch_binance_klines(s, itv, limit)
        except Exception:
            return _fetch_okx_klines(s, itv, limit)

    try:
        c1h = _get(sym, "1h")
        c15 = _get(sym, "15m")
        if include_btc:
            b1h = c1h if sym == "BTCUSDT" else _get("BTCUSDT", "1h")
            b15 = c15 if sym == "BTCUSDT" else _get("BTCUSDT", "15m")
        else:
            b1h = b15 = None
    except Exception as exc:
        if not fallback_offline:
            raise
        actual_source = "offline_fallback"
        fallback_reason = str(exc)
        c1h = generate_offline_candles(sym, interval="1h", limit=limit)
        c15 = generate_offline_candles(sym, interval="15m", limit=limit)
        b1h = generate_offline_candles("BTCUSDT", interval="1h", limit=limit) if include_btc else None
        b15 = generate_offline_candles("BTCUSDT", interval="15m", limit=limit) if include_btc else None

    last_ts = int(c1h[-1]["time"])
    ts_utc = _dt.datetime.fromtimestamp(last_ts, tz=_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "symbol": sym,
        "source_requested": src,
        "source_used": actual_source,
        "fallback_reason": fallback_reason,
        "timestamp_utc": ts_utc,
        "candles_1h": c1h,
        "candles_15m": c15,
        "btc_candles_1h": b1h,
        "btc_candles_15m": b15,
    }


def candles_to_array(candles: list[dict[str, Any]] | list[list[float]] | np.ndarray) -> np.ndarray:
    """Convert list of candle dicts or [o,h,l,c,v] rows into contiguous float32 (N, 5)."""
    if isinstance(candles, np.ndarray):
        arr = np.asarray(candles, dtype=np.float32)
    elif len(candles) > 0 and isinstance(candles[0], dict):
        rows = [
            [
                float(c.get("open", c.get("o"))),
                float(c.get("high", c.get("h"))),
                float(c.get("low", c.get("l"))),
                float(c.get("close", c.get("c"))),
                float(c.get("volume", c.get("v"))),
            ]
            for c in candles  # type: ignore[union-attr]
        ]
        arr = np.asarray(rows, dtype=np.float32)
    else:
        arr = np.asarray(candles, dtype=np.float32)

    if arr.ndim != 2 or arr.shape[1] != 5 or arr.shape[0] < WIN_LEN:
        raise ValueError(f"Expected OHLCV shape (>={WIN_LEN}, 5), got {tuple(arr.shape)}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("OHLCV contains NaN or Inf values.")
    if np.any(arr[:, :4] <= 0.0):
        raise ValueError("OHLC prices must be strictly positive (> 0).")
    if np.any(arr[:, 4] < 0.0):
        raise ValueError("Volume must be non-negative (>= 0).")
    return np.ascontiguousarray(arr[-WIN_LEN:], dtype=np.float32)
