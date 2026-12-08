"""FastAPI Full Web Application & REST/SSE API Server for MobiusDM Console."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Union

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from mobiusdm_console import __version__
from mobiusdm_console.engine import EngineManager
from mobiusdm_console.market_data import (
    POPULAR_SYMBOLS,
    candles_to_array,
    fetch_raw_ohlcv_bundle,
    normalize_symbol,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
OHLCVRow = Union[list[float], dict[str, float]]


class LoadModelRequest(BaseModel):
    model_ref: str = Field(..., description="Hugging Face repo ID or local checkpoint directory path.")
    quant: str = Field("bf16", pattern="^(bf16|fp16|4bit|8bit|fp32)$")
    device: str = Field("auto")


class AnalyzeRequest(BaseModel):
    symbol: str = Field("ETHUSDT", description="Trading pair symbol, e.g. ETHUSDT / BTCUSDT / SOLUSDT.")
    source: str = Field("binance", description="Auto-fetch market source when raw OHLCV omitted: binance | okx | offline.")
    timestamp_utc: Union[int, float, str, None] = Field(None, description="Optional UTC decision timestamp.")
    ohlcv_1h: list[OHLCVRow] | None = Field(None, description="Optional >=256 raw 1h OHLCV bars; auto-fetched if omitted.")
    ohlcv_15m: list[OHLCVRow] | None = Field(None, description="Optional >=256 raw 15m OHLCV bars; auto-fetched if omitted.")
    btc_1h: list[OHLCVRow] | None = Field(None, description="Optional >=256 raw BTC 1h OHLCV bars (auto-fetched for v2_pro).")
    btc_15m: list[OHLCVRow] | None = Field(None, description="Optional >=256 raw BTC 15m OHLCV bars (auto-fetched for v2_pro).")
    max_new_tokens: int = Field(2048, ge=256, le=4096)


class WatchlistRequest(BaseModel):
    symbols: list[str] = Field(default_factory=lambda: ["ETHUSDT", "BTCUSDT", "SOLUSDT", "BNBUSDT"], min_length=1, max_length=24)
    source: str = Field("binance")
    max_new_tokens: int = Field(2048, ge=256, le=4096)


def _resolve_arrays(engine: Any, req: AnalyzeRequest) -> tuple[str, Any, Any, Any, Any, Any]:
    sym = normalize_symbol(req.symbol)
    if req.ohlcv_1h is not None and req.ohlcv_15m is not None:
        try:
            x1h = candles_to_array(req.ohlcv_1h)
            x15 = candles_to_array(req.ohlcv_15m)
            if engine.use_btc:
                if req.btc_1h is None or req.btc_15m is None:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Model '{engine.version_tag}' requires btc_1h and btc_15m when passing custom OHLCV.",
                    )
                b1h = candles_to_array(req.btc_1h)
                b15 = candles_to_array(req.btc_15m)
            else:
                b1h = b15 = None
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return sym, x1h, x15, b1h, b15, req.timestamp_utc

    bundle = fetch_raw_ohlcv_bundle(sym, source=req.source, include_btc=engine.use_btc, fallback_offline=True)
    x1h = candles_to_array(bundle["candles_1h"])
    x15 = candles_to_array(bundle["candles_15m"])
    b1h = candles_to_array(bundle["btc_candles_1h"]) if engine.use_btc and bundle["btc_candles_1h"] else None
    b15 = candles_to_array(bundle["btc_candles_15m"]) if engine.use_btc and bundle["btc_candles_15m"] else None
    return sym, x1h, x15, b1h, b15, (req.timestamp_utc or bundle["timestamp_utc"])


def create_app(engine_or_manager: Any | None = None) -> FastAPI:
    if isinstance(engine_or_manager, EngineManager):
        manager = engine_or_manager
    else:
        manager = EngineManager(initial_engine=engine_or_manager)

    started_at = time.time()
    stats = {"requests_served": 0}

    def _require_engine() -> Any:
        try:
            return manager.get_ready_engine()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    app = FastAPI(
        title="MobiusDM Console — Full Web Deep-Think Quant Platform (v2-Lite & v2-Pro)",
        version=__version__,
        description=(
            "Full Web Interface + REST & Live SSE Streaming API for MobiusDM-v2-Lite-4B (single-coin raw OHLCV 1h/15m) "
            "and MobiusDM-v2-Pro-4B (Target + BTC dual-stream raw OHLCV 1h/15m, zero external indicators, zero standalone ONNX)."
        ),
    )

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        idx = STATIC_DIR / "index.html"
        if not idx.exists():
            return {"message": "MobiusDM Console API is running. Visit /docs for OpenAPI UI."}
        return FileResponse(str(idx))

    @app.get("/health")
    def health() -> dict[str, Any]:
        st = manager.status()
        active = st["active_model"]
        return {
            "status": "ok",
            "version": __version__,
            "model_state": st["state"],
            "loaded": st["loaded"],
            "model_name": active["model_name"] if active else None,
            "version_tag": active["version_tag"] if active else None,
            "requires_btc": active["requires_btc"] if active else None,
            "quant": active["quant"] if active else None,
            "device": active["device"] if active else None,
            "uptime_sec": round(time.time() - started_at, 1),
            "requests_served": stats["requests_served"],
        }

    @app.get("/info")
    def info() -> dict[str, Any]:
        st = manager.status()
        active = st["active_model"] or {}
        return {
            "version": __version__,
            "model_state": st["state"],
            "loaded": st["loaded"],
            "active_model": st["active_model"],
            "hardware": st["hardware"],
            "standalone_decision_onnx": False,
            "zero_external_indicators": True,
            "requires_btc": active.get("requires_btc", False),
            "version_tag": active.get("version_tag"),
            "quant": active.get("quant"),
            "device": active.get("device"),
            "popular_symbols": list(POPULAR_SYMBOLS),
            "endpoints": [
                "GET /",
                "GET /health",
                "GET /info",
                "GET /api/models/status",
                "POST /api/models/load",
                "POST /api/models/unload",
                "GET /api/market/ohlcv",
                "POST /v1/analyze",
                "POST /v1/analyze/stream",
                "POST /v1/watchlist/stream",
                "GET /docs",
            ],
        }

    @app.get("/api/models/status")
    def models_status() -> dict[str, Any]:
        return manager.status()

    @app.post("/api/models/load")
    def models_load(req: LoadModelRequest) -> dict[str, Any]:
        return manager.load_async(req.model_ref.strip(), device=req.device, quant=req.quant)

    @app.post("/api/models/unload")
    def models_unload() -> dict[str, Any]:
        return manager.unload()

    @app.get("/api/market/ohlcv")
    def get_market_ohlcv(
        symbol: str = Query("ETHUSDT"),
        source: str = Query("binance"),
        limit: int = Query(280, ge=256, le=300),
    ) -> dict[str, Any]:
        use_btc = bool(manager.engine.use_btc) if manager.engine is not None else False
        return fetch_raw_ohlcv_bundle(
            symbol=symbol,
            source=source,
            include_btc=use_btc,
            limit=limit,
            fallback_offline=True,
        )

    @app.post("/v1/analyze")
    def analyze(req: AnalyzeRequest) -> dict[str, Any]:
        engine = _require_engine()
        sym, x1h, x15, b1h, b15, ts = _resolve_arrays(engine, req)
        res = engine.analyze(
            symbol=sym,
            ohlcv_1h=x1h,
            ohlcv_15m=x15,
            btc_1h=b1h,
            btc_15m=b15,
            timestamp_utc=ts,
            max_new_tokens=req.max_new_tokens,
        )
        stats["requests_served"] += 1
        return res

    @app.post("/v1/analyze/stream")
    def analyze_stream(req: AnalyzeRequest) -> StreamingResponse:
        engine = _require_engine()
        sym, x1h, x15, b1h, b15, ts = _resolve_arrays(engine, req)

        def _event_gen():
            try:
                for ev in engine.stream_analyze(
                    symbol=sym,
                    ohlcv_1h=x1h,
                    ohlcv_15m=x15,
                    btc_1h=b1h,
                    btc_15m=b15,
                    timestamp_utc=ts,
                    max_new_tokens=req.max_new_tokens,
                ):
                    if ev.get("event") == "done":
                        stats["requests_served"] += 1
                    yield f"event: {ev['event']}\ndata: {json.dumps(ev, ensure_ascii=False)}\n\n"
            except Exception as exc:
                err_ev = {"event": "error", "message": str(exc)}
                yield f"event: error\ndata: {json.dumps(err_ev, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            _event_gen(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"},
        )

    @app.post("/v1/watchlist/stream")
    def watchlist_stream(req: WatchlistRequest) -> StreamingResponse:
        engine = _require_engine()
        syms = [normalize_symbol(s) for s in req.symbols if s.strip()]

        def _scan_gen():
            total = len(syms)
            for idx, sym in enumerate(syms, start=1):
                yield f"event: symbol_start\ndata: {json.dumps({'event': 'symbol_start', 'index': idx, 'total': total, 'symbol': sym}, ensure_ascii=False)}\n\n"
                try:
                    bundle = fetch_raw_ohlcv_bundle(sym, source=req.source, include_btc=engine.use_btc, fallback_offline=True)
                    x1h = candles_to_array(bundle["candles_1h"])
                    x15 = candles_to_array(bundle["candles_15m"])
                    b1h = candles_to_array(bundle["btc_candles_1h"]) if engine.use_btc and bundle["btc_candles_1h"] else None
                    b15 = candles_to_array(bundle["btc_candles_15m"]) if engine.use_btc and bundle["btc_candles_15m"] else None
                    res = engine.analyze(
                        symbol=sym,
                        ohlcv_1h=x1h,
                        ohlcv_15m=x15,
                        btc_1h=b1h,
                        btc_15m=b15,
                        timestamp_utc=bundle["timestamp_utc"],
                        max_new_tokens=req.max_new_tokens,
                    )
                    stats["requests_served"] += 1
                    payload = {"event": "symbol_done", "index": idx, "total": total, "symbol": sym, "bundle": bundle, "result": res}
                    yield f"event: symbol_done\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
                except Exception as exc:
                    err = {"event": "symbol_error", "index": idx, "total": total, "symbol": sym, "message": str(exc)}
                    yield f"event: symbol_error\ndata: {json.dumps(err, ensure_ascii=False)}\n\n"
            yield f"event: watchlist_done\ndata: {json.dumps({'event': 'watchlist_done', 'total': total}, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            _scan_gen(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"},
        )

    return app
