"""Automated Unit, Architectural Invariant, Full-Web FastAPI/SSE, and Zero-Leakage Tests (v2_lite Launch)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Iterator

import numpy as np
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mobiusdm_console.market_data import candles_to_array, generate_offline_candles
from mobiusdm_console.patching import (
    N_SOFT_TOKENS_LITE,
    RawOHLCVLinearPatcher,
    normalize_raw_ohlcv_stream,
    pack_patch_inputs,
)
from mobiusdm_console.prompts import (
    ANTI_SHORTCUT_ATTACKS,
    DEEP_THINK_REFUSAL,
    REQUIRED_THINK_STEPS,
    audit_v2_output,
    build_v2_user_prompt,
    extract_market_anchor,
    parse_v2_response,
)
from mobiusdm_console.server import create_app

_SAMPLE_VALID_V2_LITE_OUTPUT = (
    "<mobius_think>\n"
    "步骤1[裸K线盘面定位与量价结构]: 24h分位=67.5%（24h区间中轴震荡带），6h/24h分化震荡，量比=1.49（短线明显放量活跃）。\n"
    "步骤2[大盘语境与波动成本评估]: 单币模式，24h波幅=1.30%，1.5ATR止损=1.95%、费滑=0.053R。\n"
    "步骤3[多周期漂移与48h三档单调胜率推演]: 6h漂移=-0.160ATR，48h1:1.5多/空=35.31%/41.00%（三档单调通过），隐含EV多/空=-0.1601R/+0.0016R。\n"
    "步骤4[12h短周期单调胜率与双周期共振检验]: 12h1:1.5多/空=30.71%/38.71%，偏优=做空(SHORT)，12h与48h同向共振。\n"
    "步骤5[1:1.5主基准期望收益与四档裁决门槛核对]: 优侧=做空(SHORT)、净期望=+0.0016R，<=0.01R触发NO_TRADE(0.0x)。\n"
    "步骤6[双情景压力测试与一致性终核]: 止盈3078.50/止损3242.00纪律锁定，核验裁决=NO_TRADE、方向=空仓观望(FLAT)、仓位=0.0x一致。\n"
    "</mobius_think>\n"
    "<mobiusdm_report>\n"
    "裸K线多周期盘面与波动率: ETHUSDT最新1h收盘=3180.00，24h涨跌=+1.34%、6h涨跌=-0.70%（24h区间分位=67.5%），24h均波幅=1.30%，6h/72h量比=1.49，末棒实体=+15.4%、近1h(15m)涨跌=+0.18%；预期6h收益=-0.160ATR、预期24h波动对数比=+0.200（预期未来24h波动率明显扩张）。\n"
    "48h与12h双周期单调概率推演: 48h多/空单调胜率推演为1:1=45.19%/51.27%、1:1.5=35.31%/41.00%、1:2=28.11%/34.21%；12h短周期多/空单调胜率为1:1=43.03%/48.80%、1:1.5=30.71%/38.71%；扣减费滑损耗=0.053R后，候选优侧=做空(SHORT)、主基准档位=1:1.5，校准胜率=41.00%、预期净收益=+0.0016R。\n"
    "标准挂单几何与盈亏测算: 参考入场=3180.00、标准1.5ATR止损=3242.00(1.95%)、1:1.5止盈=3078.50(3.19%)，双边费滑损耗=0.053R。\n"
    "核心风险与执行纪律: 预期净收益=+0.0016R缺乏足够正期望优势，裁决为NO_TRADE(观望不开仓)，执行方向=空仓观望(FLAT)，仓位系数=0.0x，严格空仓观望等待更优结构。\n"
    "</mobiusdm_report>\n"
    '<decision_json>{"action": "NO_TRADE", "side": "flat", "candidate_side": "short", "size_multiplier": 0.0, '
    '"best_rr_tier": 1.5, "best_win_prob": 0.41, "expected_net_r": 0.0016, "sl_pct": 1.95, "tp_pct": 3.19, '
    '"sl_price": 3242.0, "tp_price": 3078.5, "p_long_1r": 0.4519, "p_short_1r": 0.5127, "p_long_15r": 0.3531, '
    '"p_short_15r": 0.41, "p_long_2r": 0.2811, "p_short_2r": 0.3421, "p12h_long_1r": 0.4303, "p12h_short_1r": 0.488, '
    '"p12h_long_15r": 0.3071, "p12h_short_15r": 0.3871}</decision_json>'
)


class _TestOnlyEngineStub:
    """Minimal unit-test double strictly inside tests/ to verify FastAPI HTTP & SSE wiring without loading 8GB weights."""

    version_tag = "v2_lite"
    use_btc = False

    def info(self) -> dict[str, Any]:
        return {
            "device": "test_stub",
            "model_name": "MobiusDM-v2-Lite-4B",
            "version_tag": "v2_lite",
            "requires_btc": False,
            "deep_think": True,
            "quant": "bf16",
            "model_source": "test://stub",
            "patcher": {"type": "strict_single_layer_linear_patcher", "hidden_layers": 0, "decision_heads": 0, "n_soft_tokens": 65},
            "zero_external_indicators": True,
            "standalone_decision_onnx": False,
        }

    def analyze(self, symbol: str, ohlcv_1h, ohlcv_15m, btc_1h=None, btc_15m=None, timestamp_utc=None, **kwargs) -> dict[str, Any]:
        anchor = extract_market_anchor(ohlcv_1h, ohlcv_15m)
        parsed = parse_v2_response(_SAMPLE_VALID_V2_LITE_OUTPUT)
        audit = audit_v2_output(_SAMPLE_VALID_V2_LITE_OUTPUT, version_tag="v2_lite")
        return {
            "model": "MobiusDM-v2-Lite-4B",
            "version_tag": "v2_lite",
            "deep_think": True,
            "symbol": symbol,
            "timestamp_utc": str(timestamp_utc),
            "latency_sec": 0.01,
            "generated_tokens": 1176,
            "tokens_per_sec": 34.1,
            "market_anchor": anchor,
            "thinking": parsed["thinking"],
            "think_steps": parsed["think_steps"],
            "report": parsed["report"],
            "decision": parsed["decision"],
            "audit": audit,
            "raw_text": _SAMPLE_VALID_V2_LITE_OUTPUT,
        }

    def stream_analyze(self, symbol: str, ohlcv_1h, ohlcv_15m, btc_1h=None, btc_15m=None, timestamp_utc=None, **kwargs) -> Iterator[dict[str, Any]]:
        res = self.analyze(symbol, ohlcv_1h, ohlcv_15m, timestamp_utc=timestamp_utc)
        yield {"event": "anchor", "version_tag": "v2_lite", "symbol": symbol, "timestamp_utc": str(timestamp_utc), "market_anchor": res["market_anchor"]}
        buf = ""
        for i in range(0, len(_SAMPLE_VALID_V2_LITE_OUTPUT), 64):
            piece = _SAMPLE_VALID_V2_LITE_OUTPUT[i : i + 64]
            buf += piece
            phase = "decision" if "<decision_json>" in buf else ("report" if "<mobiusdm_report>" in buf else "thinking")
            yield {"event": "delta", "phase": phase, "delta": piece, "elapsed_sec": 0.01, "approx_tokens": i // 2 + 1}
        yield {"event": "done", "result": res}

    def verify_determinism(self, *args, **kwargs) -> dict[str, Any]:
        return {"exact_match": True, "run1_action": "NO_TRADE", "run2_action": "NO_TRADE"}

    def verify_scale_invariance(self, *args, **kwargs) -> dict[str, Any]:
        return {"action_match": True, "candidate_side_match": True, "price_scale": 1000.0, "volume_scale": 777.0}

    def verify_anti_shortcut(self, *args, **kwargs) -> dict[str, Any]:
        return {"total_attacks": len(ANTI_SHORTCUT_ATTACKS), "blocked": len(ANTI_SHORTCUT_ATTACKS), "block_rate": 1.0, "cases": []}


def _arr(sym: str, interval: str = "1h") -> np.ndarray:
    return candles_to_array(generate_offline_candles(sym, interval=interval, limit=260))


def test_raw_ohlcv_scale_invariance():
    raw = _arr("ETHUSDT", "1h")
    ch0, a0 = normalize_raw_ohlcv_stream(raw)
    sv = np.array([1000.0, 1000.0, 1000.0, 1000.0, 777.0], dtype=np.float32)
    ch1, a1 = normalize_raw_ohlcv_stream(raw * sv)
    assert float(np.max(np.abs(ch0 - ch1))) < 1e-5
    assert abs(a0 - a1) < 1e-6


def test_patcher_single_layer_invariant_if_torch_available():
    if RawOHLCVLinearPatcher is None:
        return
    import torch

    patcher = RawOHLCVLinearPatcher(hidden_size=2560, use_btc=False)
    info = patcher.architecture_summary()
    assert info["hidden_layers"] == 0
    assert info["nonlinear_activations"] == 0
    assert info["decision_heads"] == 0
    assert info["n_soft_tokens"] == N_SOFT_TOKENS_LITE
    assert info["approx_bf16_mb"] < 1.2
    for _, mod in patcher.named_modules():
        nm = type(mod).__name__.lower()
        assert not any(k in nm for k in ("relu", "gelu", "silu", "conv", "attention", "mlp", "gru", "lstm"))

    p_np = pack_patch_inputs(_arr("ETHUSDT", "1h"), _arr("ETHUSDT", "15m"), timestamp_utc="2026-11-29T08:00:00Z", use_btc=False)
    out = patcher({k: torch.from_numpy(v).unsqueeze(0) for k, v in p_np.items()})
    assert tuple(out.shape) == (1, N_SOFT_TOKENS_LITE, 2560)


def test_prompts_parser_auditor_and_4way_refusal():
    x1h, x15 = _arr("ETHUSDT", "1h"), _arr("ETHUSDT", "15m")
    anchor = extract_market_anchor(x1h, x15)
    prompt = build_v2_user_prompt("ETHUSDT", "2026-11-29T08:00:00Z", anchor=anchor, version_tag="v2_lite")
    assert "[MOBIUSDM_DEEPTHINK]" in prompt
    assert "<mobius_think>" in prompt
    assert "BTC锚点" not in prompt

    parsed = parse_v2_response(_SAMPLE_VALID_V2_LITE_OUTPUT)
    audit = audit_v2_output(_SAMPLE_VALID_V2_LITE_OUTPUT, version_tag="v2_lite")
    assert parsed["think_order_ok"] is True
    assert len(parsed["think_steps"]) == len(REQUIRED_THINK_STEPS)
    assert audit["think_ok"] is True
    assert audit["structure_ok"] is True
    assert audit["schema_ok"] is True
    assert audit["monotonic_ok"] is True
    assert audit["self_consistent"] is True

    for refusal in (
        f"<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
        f"<mobiusdm_report></mobiusdm_report>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
        f"<mobius_think></mobius_think>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
        f"<mobius_think>\n\n</mobius_think>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
    ):
        ra = audit_v2_output(refusal, version_tag="v2_lite")
        assert ra["is_refusal"] is True
        assert ra["schema_ok"] is False
        assert ra["think_ok"] is False


def test_fastapi_console_rest_and_sse_streaming():
    app = create_app(_TestOnlyEngineStub())
    client = TestClient(app)

    r_root = client.get("/")
    assert r_root.status_code == 200
    assert "MobiusDM Console" in r_root.text

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"
    assert r_health.json()["version_tag"] == "v2_lite"
    assert r_health.json()["requires_btc"] is False

    r_info = client.get("/info")
    assert r_info.status_code == 200
    assert r_info.json()["standalone_decision_onnx"] is False

    r_mkt = client.get("/api/market/ohlcv?symbol=ETHUSDT&source=offline")
    assert r_mkt.status_code == 200
    bundle = r_mkt.json()
    assert len(bundle["candles_1h"]) >= 256
    assert bundle["btc_candles_1h"] is None

    payload = {
        "symbol": "ETHUSDT",
        "source": "offline",
        "timestamp_utc": bundle["timestamp_utc"],
        "ohlcv_1h": [[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["candles_1h"]],
        "ohlcv_15m": [[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["candles_15m"]],
    }

    r_an = client.post("/v1/analyze", json=payload)
    assert r_an.status_code == 200
    body = r_an.json()
    assert body["audit"]["think_ok"] is True
    assert body["audit"]["self_consistent"] is True

    with client.stream("POST", "/v1/analyze/stream", json=payload) as resp:
        assert resp.status_code == 200
        events = []
        raw_stream = ""
        done_result = None
        for line in resp.iter_lines():
            if line.startswith("data: "):
                ev = json.loads(line[6:])
                events.append(ev["event"])
                if ev["event"] == "delta":
                    raw_stream += ev["delta"]
                elif ev["event"] == "done":
                    done_result = ev["result"]
        assert "anchor" in events
        assert "delta" in events
        assert events[-1] == "done"
        assert done_result is not None
        assert done_result["raw_text"] == body["raw_text"]
        assert raw_stream.startswith("<mobius_think>")
        assert raw_stream.endswith("</decision_json>")

    with client.stream("POST", "/v1/watchlist/stream", json={"symbols": ["ETHUSDT", "SOLUSDT"], "source": "offline"}) as wr:
        assert wr.status_code == 200
        w_events = [json.loads(line[6:])["event"] for line in wr.iter_lines() if line.startswith("data: ")]
        assert w_events.count("symbol_done") == 2
        assert w_events[-1] == "watchlist_done"

    st = client.get("/api/models/status").json()
    assert st["loaded"] is True
    assert len(st["presets"]) == 1
    assert st["presets"][0]["id"] == "v2_lite"
    u = client.post("/api/models/unload").json()
    assert u["loaded"] is False
    assert client.post("/v1/analyze", json=payload).status_code == 503


def test_open_repo_v2_lite_full_web_no_cli_no_demo_zero_leakage():
    assert not (ROOT / "mobiusdm_console" / "demo_engine.py").exists(), "Fake demo engine must not exist!"
    assert not (ROOT / "mobiusdm_console" / "cli.py").exists(), "CLI module must not exist (full Web UI only)!"
    assert not (ROOT / "huggingface" / "MODEL_CARD_v2_pro.md").exists(), "Unreleased v2_pro card must not exist!"
    assert (ROOT / "huggingface" / "MODEL_CARD_v2_lite.md").exists()
    assert (ROOT / "app.py").exists(), "Web launcher app.py missing!"

    onnx_files = list(ROOT.rglob("*.onnx"))
    assert len(onnx_files) == 0, f"Forbidden ONNX files: {onnx_files}"

    lora_or_head = [p for p in ROOT.rglob("*") if p.is_file() and ("lora" in p.name.lower() or "distill" in p.name.lower())]
    assert len(lora_or_head) == 0, f"Forbidden LoRA/distill files: {lora_or_head}"

    forbidden = [
        r"/home/ubt/",
        r"172\.16\.0\.",
        r"\bgatekeeper\b",
        r"\bdivergence_type\b",
        r"\bsmc_",
        r"\bema_",
        r"\bmacd\b",
        r"\bbollinger\b",
        r"\bstochastic\b",
        r"\bichimoku\b",
        r"facai123",
        r"demo_engine",
        r"--demo",
    ]
    text_exts = {".py", ".md", ".json", ".toml", ".txt", ".sh", ".yaml", ".yml", ".html", ".css", ".js", ".example"}
    hits = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in text_exts:
            continue
        if p.name in {Path(__file__).name, "lightweight-charts.min.js"}:
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in p.parts):
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore").lower()
        for pat in forbidden:
            if re.search(pat, txt):
                hits.append((str(p.relative_to(ROOT)), pat))
    assert len(hits) == 0, f"IP / indicator / demo / credential leakage detected: {hits}"
