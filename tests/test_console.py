"""Automated Unit, Architectural Invariant, Full-Web FastAPI/SSE, and Zero-Leakage Tests (v2-Lite & v2-Pro)."""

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
    N_SOFT_TOKENS_PRO,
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

_SAMPLE_VALID_V2_PRO_OUTPUT = (
    "<mobius_think>\n"
    "步骤1[裸K线盘面定位与量价结构]: 24h分位=28.4%（24h区间中轴震荡带），6h/24h同向下行，量比=1.32（短线明显放量活跃）。\n"
    "步骤2[大盘语境与波动成本评估]: 相对BTC=-1.85%（明显弱于BTC），24h波幅=1.20%，1.5ATR止损=1.80%、费滑=0.044R。\n"
    "步骤3[多周期漂移与48h三档单调胜率推演]: 6h漂移=-0.310ATR，48h1:1.5多/空=31.20%/43.80%（三档单调通过），隐含EV多/空=-0.2504R/+0.0703R。\n"
    "步骤4[12h短周期单调胜率与双周期共振检验]: 12h1:1.5多/空=27.50%/40.10%，偏优=做空(SHORT)，12h与48h同向共振。\n"
    "步骤5[1:1.5主基准期望收益与四档裁决门槛核对]: 优侧=做空(SHORT)、净期望=+0.0703R，0.05~0.10R触发PASS(1.0x)。\n"
    "步骤6[双情景压力测试与一致性终核]: 止盈3094.14/止损3237.24纪律锁定，核验裁决=PASS、方向=做空(SHORT)、仓位=1.0x一致。\n"
    "</mobius_think>\n"
    "<mobiusdm_report>\n"
    "裸K线盘面与BTC大盘相对强弱: ETHUSDT最新1h收盘=3180.00，24h涨跌=-2.15%、6h涨跌=-0.95%（24h区间分位=28.4%），相对BTC24h强弱=-1.85%（明显弱于BTC），BTC1h收盘=88500.00，24h均波幅=1.20%，6h/72h量比=1.32，末棒实体=-42.0%、近1h(15m)涨跌=-0.35%。\n"
    "48h与12h双周期单调概率推演: 48h多/空单调胜率推演为1:1=41.50%/54.20%、1:1.5=31.20%/43.80%、1:2=24.10%/36.40%；12h短周期多/空单调胜率为1:1=38.10%/50.90%、1:1.5=27.50%/40.10%；扣减费滑损耗=0.044R后，候选优侧=做空(SHORT)、主基准档位=1:1.5，校准胜率=43.80%、预期净收益=+0.0703R。\n"
    "标准挂单几何与盈亏测算: 参考入场=3180.00、标准1.5ATR止损=3237.24(1.80%)、1:1.5止盈=3094.14(2.70%)，双边费滑损耗=0.044R。\n"
    "核心风险与执行纪律: 预期净收益=+0.0703R达到标准放行门槛，裁决为PASS(标准放行)，执行方向=做空(SHORT)，仓位系数=1.0x，入场同步挂好止损3237.24与止盈3094.14，触发止损即判定本笔逻辑失效，严禁抗单。\n"
    "</mobiusdm_report>\n"
    '<decision_json>{"action": "PASS", "side": "short", "candidate_side": "short", "size_multiplier": 1.0, '
    '"best_rr_tier": 1.5, "best_win_prob": 0.438, "expected_net_r": 0.0703, "sl_pct": 1.8, "tp_pct": 2.7, '
    '"sl_price": 3237.24, "tp_price": 3094.14, "p_long_1r": 0.415, "p_short_1r": 0.542, "p_long_15r": 0.312, '
    '"p_short_15r": 0.438, "p_long_2r": 0.241, "p_short_2r": 0.364, "p12h_long_1r": 0.381, "p12h_short_1r": 0.509, '
    '"p12h_long_15r": 0.275, "p12h_short_15r": 0.401}</decision_json>'
)


class _TestOnlyEngineStub:
    """Minimal unit-test double strictly inside tests/ to verify FastAPI HTTP & SSE wiring without loading 8GB weights."""

    def __init__(self, version_tag: str = "v2_lite"):
        self.version_tag = version_tag
        self.use_btc = version_tag == "v2_pro"
        self._sample = _SAMPLE_VALID_V2_PRO_OUTPUT if self.use_btc else _SAMPLE_VALID_V2_LITE_OUTPUT
        self._name = "MobiusDM-v2-Pro-4B" if self.use_btc else "MobiusDM-v2-Lite-4B"

    def info(self) -> dict[str, Any]:
        return {
            "device": "test_stub",
            "model_name": self._name,
            "version_tag": self.version_tag,
            "requires_btc": self.use_btc,
            "deep_think": True,
            "quant": "bf16",
            "model_source": "test://stub",
            "patcher": {
                "type": "strict_single_layer_linear_patcher",
                "hidden_layers": 0,
                "decision_heads": 0,
                "n_soft_tokens": N_SOFT_TOKENS_PRO if self.use_btc else N_SOFT_TOKENS_LITE,
            },
            "zero_external_indicators": True,
            "standalone_decision_onnx": False,
        }

    def analyze(self, symbol: str, ohlcv_1h, ohlcv_15m, btc_1h=None, btc_15m=None, timestamp_utc=None, **kwargs) -> dict[str, Any]:
        if self.use_btc and (btc_1h is None or btc_15m is None):
            raise ValueError("v2_pro requires btc_1h and btc_15m")
        anchor = extract_market_anchor(ohlcv_1h, ohlcv_15m, btc_1h=btc_1h, btc_15m=btc_15m)
        parsed = parse_v2_response(self._sample)
        audit = audit_v2_output(self._sample, version_tag=self.version_tag)
        return {
            "model": self._name,
            "version_tag": self.version_tag,
            "deep_think": True,
            "symbol": symbol,
            "timestamp_utc": str(timestamp_utc),
            "latency_sec": 0.01,
            "generated_tokens": 1180,
            "tokens_per_sec": 34.1,
            "market_anchor": anchor,
            "thinking": parsed["thinking"],
            "think_steps": parsed["think_steps"],
            "report": parsed["report"],
            "decision": parsed["decision"],
            "audit": audit,
            "raw_text": self._sample,
        }

    def stream_analyze(self, symbol: str, ohlcv_1h, ohlcv_15m, btc_1h=None, btc_15m=None, timestamp_utc=None, **kwargs) -> Iterator[dict[str, Any]]:
        res = self.analyze(symbol, ohlcv_1h, ohlcv_15m, btc_1h=btc_1h, btc_15m=btc_15m, timestamp_utc=timestamp_utc)
        yield {"event": "anchor", "version_tag": self.version_tag, "symbol": symbol, "timestamp_utc": str(timestamp_utc), "market_anchor": res["market_anchor"]}
        buf = ""
        for i in range(0, len(self._sample), 64):
            piece = self._sample[i : i + 64]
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

    for use_btc, expected_tokens, max_mb in (
        (False, N_SOFT_TOKENS_LITE, 1.2),
        (True, N_SOFT_TOKENS_PRO, 2.8),
    ):
        patcher = RawOHLCVLinearPatcher(hidden_size=2560, use_btc=use_btc)
        info = patcher.architecture_summary()
        assert info["hidden_layers"] == 0
        assert info["nonlinear_activations"] == 0
        assert info["decision_heads"] == 0
        assert info["n_soft_tokens"] == expected_tokens
        assert info["approx_bf16_mb"] < max_mb
        for _, mod in patcher.named_modules():
            nm = type(mod).__name__.lower()
            assert not any(k in nm for k in ("relu", "gelu", "silu", "conv", "attention", "mlp", "gru", "lstm"))

        p_np = pack_patch_inputs(
            _arr("ETHUSDT", "1h"),
            _arr("ETHUSDT", "15m"),
            btc_1h=_arr("BTCUSDT", "1h") if use_btc else None,
            btc_15m=_arr("BTCUSDT", "15m") if use_btc else None,
            timestamp_utc="2026-11-29T08:00:00Z",
            use_btc=use_btc,
        )
        out = patcher({k: torch.from_numpy(v).unsqueeze(0) for k, v in p_np.items()})
        assert tuple(out.shape) == (1, expected_tokens, 2560)


def test_prompts_parser_auditor_and_4way_refusal():
    x1h, x15 = _arr("ETHUSDT", "1h"), _arr("ETHUSDT", "15m")
    b1h, b15 = _arr("BTCUSDT", "1h"), _arr("BTCUSDT", "15m")

    # v2_lite prompt & audit
    anchor_lite = extract_market_anchor(x1h, x15)
    prompt_lite = build_v2_user_prompt("ETHUSDT", "2026-11-29T08:00:00Z", anchor=anchor_lite, version_tag="v2_lite")
    assert "[MOBIUSDM_DEEPTHINK]" in prompt_lite
    assert "<mobius_think>" in prompt_lite
    assert "BTC锚点" not in prompt_lite

    parsed_lite = parse_v2_response(_SAMPLE_VALID_V2_LITE_OUTPUT)
    audit_lite = audit_v2_output(_SAMPLE_VALID_V2_LITE_OUTPUT, version_tag="v2_lite")
    assert parsed_lite["think_order_ok"] is True
    assert len(parsed_lite["think_steps"]) == len(REQUIRED_THINK_STEPS)
    assert all(audit_lite[k] is True for k in ("think_ok", "structure_ok", "schema_ok", "monotonic_ok", "self_consistent"))

    # v2_pro prompt & audit (with BTC macro context)
    anchor_pro = extract_market_anchor(x1h, x15, btc_1h=b1h, btc_15m=b15)
    assert "btc_close_1h" in anchor_pro and "rel_strength_24h_pct" in anchor_pro
    prompt_pro = build_v2_user_prompt("ETHUSDT", "2026-11-29T08:00:00Z", anchor=anchor_pro, version_tag="v2_pro")
    assert "[MOBIUSDM_DEEPTHINK]" in prompt_pro
    assert "BTC锚点" in prompt_pro

    parsed_pro = parse_v2_response(_SAMPLE_VALID_V2_PRO_OUTPUT)
    audit_pro = audit_v2_output(_SAMPLE_VALID_V2_PRO_OUTPUT, version_tag="v2_pro")
    assert parsed_pro["think_order_ok"] is True
    assert all(audit_pro[k] is True for k in ("think_ok", "structure_ok", "schema_ok", "monotonic_ok", "self_consistent"))

    for vt in ("v2_lite", "v2_pro"):
        for refusal in (
            f"<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
            f"<mobiusdm_report></mobiusdm_report>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
            f"<mobius_think></mobius_think>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
            f"<mobius_think>\n\n</mobius_think>\n<decision_json>{DEEP_THINK_REFUSAL}</decision_json>",
        ):
            ra = audit_v2_output(refusal, version_tag=vt)
            assert ra["is_refusal"] is True
            assert ra["schema_ok"] is False
            assert ra["think_ok"] is False


def test_fastapi_console_rest_and_sse_streaming():
    app = create_app(_TestOnlyEngineStub("v2_lite"))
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
    assert [p["id"] for p in st["presets"]] == ["v2_lite", "v2_pro"]
    assert st["presets"][0]["requires_btc"] is False
    assert st["presets"][1]["requires_btc"] is True
    assert st["presets"][1]["soft_tokens"] == N_SOFT_TOKENS_PRO
    u = client.post("/api/models/unload").json()
    assert u["loaded"] is False
    assert client.post("/v1/analyze", json=payload).status_code == 503


def test_fastapi_console_v2_pro_btc_context_and_validation():
    app = create_app(_TestOnlyEngineStub("v2_pro"))
    client = TestClient(app)

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["version_tag"] == "v2_pro"
    assert r_health.json()["requires_btc"] is True

    r_mkt = client.get("/api/market/ohlcv?symbol=ETHUSDT&source=offline")
    assert r_mkt.status_code == 200
    bundle = r_mkt.json()
    assert len(bundle["candles_1h"]) >= 256
    assert bundle["btc_candles_1h"] is not None and len(bundle["btc_candles_1h"]) >= 256
    assert bundle["btc_candles_15m"] is not None and len(bundle["btc_candles_15m"]) >= 256

    # Missing BTC arrays when supplying custom OHLCV must fail fast with HTTP 400
    bad_payload = {
        "symbol": "ETHUSDT",
        "source": "offline",
        "timestamp_utc": bundle["timestamp_utc"],
        "ohlcv_1h": [[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["candles_1h"]],
        "ohlcv_15m": [[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["candles_15m"]],
    }
    assert client.post("/v1/analyze", json=bad_payload).status_code == 400

    # Complete Target + BTC custom payload succeeds cleanly
    good_payload = dict(
        bad_payload,
        btc_1h=[[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["btc_candles_1h"]],
        btc_15m=[[c["open"], c["high"], c["low"], c["close"], c["volume"]] for c in bundle["btc_candles_15m"]],
    )
    r_an = client.post("/v1/analyze", json=good_payload)
    assert r_an.status_code == 200
    body = r_an.json()
    assert body["version_tag"] == "v2_pro"
    assert body["audit"]["think_ok"] is True
    assert body["audit"]["structure_ok"] is True
    assert body["audit"]["self_consistent"] is True

    # Auto-fetch mode (omitting custom OHLCV) automatically loads BTC context
    r_auto = client.post("/v1/analyze", json={"symbol": "SOLUSDT", "source": "offline"})
    assert r_auto.status_code == 200
    assert "btc_close_1h" in r_auto.json()["market_anchor"]


def test_benchmark_v1_1_dataset_contains_causal_btc_streams():
    ds_path = ROOT / "benchmarks" / "mobiusdm_bench_2026.npz"
    assert ds_path.exists()
    data = np.load(ds_path)
    assert data["ohlcv_1h"].shape == (200, 256, 5)
    assert data["ohlcv_15m"].shape == (200, 256, 5)
    assert "btc_1h" in data and data["btc_1h"].shape == (200, 256, 5)
    assert "btc_15m" in data and data["btc_15m"].shape == (200, 256, 5)

    res_path = ROOT / "benchmarks" / "benchmark_results_2026.json"
    res = json.loads(res_path.read_text(encoding="utf-8"))
    assert "mobiusdm_v2_lite_4b" in res
    assert "mobiusdm_v2_pro_4b" in res
    assert res["mobiusdm_v2_pro_4b"]["active_trades"]["n"] == 26
    assert res["mobiusdm_v2_pro_4b"]["filter_edge_r"] == 0.2801


def test_open_repo_v2_family_full_web_no_cli_no_demo_zero_leakage():
    assert not (ROOT / "mobiusdm_console" / "demo_engine.py").exists(), "Fake demo engine must not exist!"
    assert not (ROOT / "mobiusdm_console" / "cli.py").exists(), "CLI module must not exist (full Web UI only)!"
    assert (ROOT / "huggingface" / "MODEL_CARD_v2_lite.md").exists()
    assert (ROOT / "huggingface" / "MODEL_CARD_v2_lite_ZH.md").exists()
    assert (ROOT / "huggingface" / "MODEL_CARD_v2_pro.md").exists()
    assert (ROOT / "huggingface" / "MODEL_CARD_v2_pro_ZH.md").exists()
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
