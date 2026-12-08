---
license: apache-2.0
language:
  - zh
  - en
base_model:
  - Qwen/Qwen3-4B-Base
library_name: transformers
pipeline_tag: text-generation
tags:
  - quantitative-finance
  - multimodal
  - time-series
  - ohlcv
  - btc-macro
  - deep-think
  - reasoning
  - crypto
  - qwen3
  - mobiusdm
---

# MobiusDM-v2-Pro-4B

<p align="center">
  <strong>End-to-End Raw K-Line Deep-Think Quantitative Research Model (Target + BTC Macro Context <code>v2-Pro</code>)</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/Website-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="Website" /></a>
  <a href="https://github.com/MobiusQuant/MobiusDM-Console"><img src="https://img.shields.io/badge/GitHub-MobiusDM--Console-161b22?style=flat-square&logo=github&logoColor=ffffff" alt="GitHub" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-Join%20Community-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-Join%20Group-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B/blob/main/README_ZH.md">简体中文</a>
  &nbsp;·&nbsp;
  <a href="#mobiusdm-v2-open-weights-family">v2 Model Family</a>
  &nbsp;·&nbsp;
  <a href="#blind-out-of-sample-benchmark-mobiusdm-bench-2026">2026 Benchmark</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="#community--updates">Community</a>
</p>

> **About [MobiusQuant](https://www.mobiusquant.ai)** (`www.mobiusquant.ai`) — MobiusQuant is a quantitative AI research organization dedicated to **market data APIs**, **quantitative indicator research**, and **purpose-built trading foundation models**. Committed to open-source collaboration, we continuously update and release open trading models, reproducible benchmarks, and research workbenches for the community.

---

## MobiusDM v2 Open-Weights Family

| Model | Input Modality | Soft Tokens | Best Fit | 2026 Blind OOS Highlight (`N = 200`, 80 Pairs) |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B)** | Single-coin raw `1H + 15M` OHLCV | `65` (`0.99 MB`) | Zero-dependency single-coin ranking & broad probability calibration | `0.5756` Mean AUC · `0.2351` Brier · `39` active (`+0.0624R`, `PF 1.105`) |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B)** *(This Model)* | **Target + BTC** dual-stream raw `1H + 15M` OHLCV | `97` (`2.42 MB`) | **High-selectivity altcoin / cross-asset filtering & BTC macro alignment** | **`26` active (`13.0%`) · `+0.2208R` · `50.0%` WR · `PF 1.417` · `+0.2801R` Filter Edge** |

Both models run natively in [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console) (`v1.1.0+`) with one-click switching in the browser—when `MobiusDM-v2-Pro-4B` is loaded, the workbench automatically fetches synchronized `BTCUSDT` `1H + 15M` raw candlesticks alongside any selected pair.

---

### Community & Updates

| Channel | Link | Focus |
| :--- | :--- | :--- |
| **Discord** | [Join MobiusQuant Discord](https://discord.com/invite/eYR75gBq6Z) | Technical support, deployment tips, quantitative research & strategy discussion |
| **Telegram** | [Join MobiusQuant Telegram](https://t.me/+QsEYULjEJB8wZmVk) | Real-time community chat, release alerts & open-source model updates |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | Official announcements, research highlights & upcoming release previews |
| **Official Website** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | Market data APIs, indicator research & MobiusQuant ecosystem |

---

**`MobiusDM-v2-Pro-4B`** is the **Target + BTC Macro-Context** edition of the MobiusDM v2 4B open-weights family. Built on `Qwen3-4B-Base` with a strict single-layer linear raw-OHLCV patch projector (`97` soft tokens, `0` hidden layers, `0` nonlinear activations, `0` external indicators, `0` standalone ONNX heads), it jointly ingests **4 raw candlestick streams** (`Target 1H`, `Target 15M`, `BTC 1H`, `BTC 15M`) and completes a full three-stage Deep-Think quantitative evaluation in **~34 seconds**:

1. **6-Step Quantitative Reasoning (`<mobius_think>`)** — Evaluates target candlestick structure, relative strength vs. BTC macro regime, volatility & fee drag, 48H/12H monotonic win probabilities, net EV threshold gating, and bull/bear stress check.
2. **Structured Quantitative Brief (`<mobiusdm_report>`)** — Summarizes target-vs-BTC relative strength, dual-horizon calibrated win rates, standard `1.5 ATR` SL / `1:1.5` TP geometry, and execution discipline.
3. **21-Key Execution Plan (`<decision_json>`)** — Outputs a deterministic, monotonic 21-field JSON decision (`NO_TRADE` / `LIGHT` / `PASS` / `STRONG`, direction, position multiplier, entry/SL/TP levels, and 10 dual-horizon probabilities).

---

## Core Highlights

- **Cross-Asset BTC Macro Context (Zero External Indicators)**: Ingests synchronized `Target (1H/15M)` + `BTCUSDT (1H/15M)` raw candlesticks through a minimal `2.42 MB` linear patcher (`97` soft tokens), capturing relative strength, macro beta drag, and cross-asset volatility expansion end-to-end.
- **High-Selectivity Risk Filtering (`+0.2801R` Filter Edge)**: On strictly unseen 2026 market data (`MobiusDM-Bench-2026`, `N = 200`, 80 pairs), `MobiusDM-v2-Pro-4B` filters out `174/200` (`87.0%`) negative-expectancy bars (`-0.0593R`, `PF 0.908`) and selectively fires **`26` high-conviction trades (`13.0%`)** achieving **`+0.2208R` mean net R**, **`50.0%` win rate at `1:1.5`**, and **`PF 1.417`**—with positive filter separation on **both** Short (`+0.2799R` active vs `-0.0482R` filtered) and Long (`-0.0274R` active vs `-0.1037R` filtered bear drawdowns).
- **100% Structural Schema & Monotonicity**: Achieves **`100.0%` 21-key JSON validity**, **`100.0%` probabilistic monotonicity**, **`99.0%` self-consistency**, **`100.0%` deterministic greedy repeatability**, **`87.5%` `×1000` price / `×777` volume scale invariance**, and **`0 / 64` (`0.0%`) shortcut bypasses** under 4-way adversarial prefill attacks.
- **Consumer-GPU Friendly (`Qwen3-4B`)**: Same compact hardware footprint as `v2-Lite-4B`—runs natively in `~8.4 GB` VRAM (BF16), `~5.2 GB` (8-bit), or `~3.5 GB` (4-bit NF4).

| Precision / Quantization | Approximate VRAM | Recommended Hardware | Speed (`~1,183 tokens`) |
| :--- | :---: | :--- | :---: |
| **BF16 (Native)** | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | `~34s` (native PyTorch) / `~12–15s` (vLLM) |
| **8-bit (`bitsandbytes`)** | `~5.2 GB` | 8 GB GPUs (RTX 3060 / 4060 / 4070 Laptop) | `~40–50s` |
| **4-bit NF4 (`bitsandbytes`)** | `~3.5 GB` | 6–8 GB consumer GPUs | `~38–48s` |
| **Apple Silicon (MPS) / CPU** | `16 GB+` RAM | M1/M2/M3/M4 Macs or multi-core CPU | Supported natively |

---

## Blind Out-of-Sample Benchmark (`MobiusDM-Bench-2026`)

Evaluated on **`MobiusDM-Bench-2026`** (`v1.1`, [`benchmarks/mobiusdm_bench_2026.npz`](https://github.com/MobiusQuant/MobiusDM-Console/tree/main/benchmarks), **`N = 200` strictly unseen 2026 crypto snapshots across `80` pairs**, `2026-01-04 .. 2026-10-26`, now bundled with bit-exact causal `BTCUSDT 1H + 15M` raw OHLCV). All models and rules below were tested on the **exact same 200 unseen 2026 bars** under identical `1.5 ATR` SL, `1:1.5` TP, and round-trip fee rules:

| Model / Strategy (`N = 200` Blind OOS, 80 Pairs) | 21-Key JSON | Monotonic | Self-Consistent | Brier ↓ | Active Trades (`n`) | Active Mean Net R | Active WR | Active PF | Filter Edge |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MobiusDM-v2-Pro-4B` (Ours, Target+BTC)** | **`100.0%`** | **`100.0%`** | `99.0%` | `0.2368` | **`26` (`13.0%`)** | **`+0.2208R`** | **`50.00%`** | **`1.417`** | **`+0.2801R`** |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) (Ours, Single-Coin)** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.2351`** | `39` (`19.5%`) | `+0.0624R` | `43.59%` | `1.105` | `+0.0741R` |
| `Qwen/Qwen3-4B` *(Zero-Shot Direct)* | `77.5%` | `32.0%` | `14.0%` | `0.2862` | `155` (`100%`) | `-0.1764R` | `34.84%` | `0.744` | — |
| `Qwen/Qwen3-4B` *(Zero-Shot Thinking, 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | `0` | — | — | — | — |
| Always-Long *(1:1.5 Unfiltered)* | — | — | — | — | `200` | `-0.0741R` | `39.00%` | `0.885` | — |
| Always-Short *(1:1.5 Unfiltered)* | — | — | — | — | `200` | `+0.0028R` | `41.50%` | `1.004` | — |
| 24H Momentum Follow | — | — | — | — | `200` | `-0.1151R` | `37.00%` | `0.828` | — |
| 24H Range Mean-Reversion | — | — | — | — | `200` | `-0.0086R` | `41.50%` | `0.986` | — |
| 24H Range Fade *(Top/Bot 25% Filter)* | — | — | — | — | `91` (`45.5%`) | `-0.0537R` | `39.56%` | `0.916` | `-0.0316R` |

### Directional & Robustness Breakdown (`MobiusDM-v2-Pro-4B`)
- **Short Setups (`160` candidates)**: `21` active trades at **`+0.2799R`** (`52.38%` WR, **`PF 1.553`**) vs `139` filtered bars at `-0.0482R` (`PF 0.925`) → **`+0.3281R`** separation.
- **Long Setups (`40` candidates, 2026 bear headwind)**: `5` active trades at `-0.0274R` (`PF 0.956`) vs `35` filtered bars at `-0.1037R` (`PF 0.843`) → **`+0.0763R`** downside protection.
- **Full-Sample Calibration Note**: Across all 200 bars (including `174` `NO_TRADE` bars clustered near neutral probabilities), `v2-Pro-4B` records `Brier = 0.2368` and full-sample 10-head ROC-AUC `0.4903` (note sampling SE `±0.041` at `N = 200`; on 2025 validation generation, `v2-Pro-4B` achieved `0.5566` ROC-AUC). If your workflow relies on **ranking every single bar continuously across the entire market**, choose [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) (`0.5756` full-sample AUC); if your workflow focuses on **strictly filtering noise and only taking high-conviction BTC-aligned trades**, choose **`MobiusDM-v2-Pro-4B`** (`+0.2208R`, `PF 1.417`, `+0.2801R` filter edge).
- **Scientific Stress Tests**: `100%` exact greedy determinism · `87.5%` action & `87.5%` side invariance under `×1000` price / `×777` volume rescaling (`16` bars) · `0 / 64` (`0.0%`) adversarial shortcut bypasses (`16/16` explicit refusal on `<decision_json>`, `15/16` on `<mobiusdm_report>`, `15/16` on blank `<mobius_think>`).

```bash
# Reproduce every number locally
git clone https://github.com/MobiusQuant/MobiusDM-Console.git && cd MobiusDM-Console
python benchmarks/run_benchmark.py --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Pro-4B
```

---

## Quick Start

> [!NOTE]
> `MobiusDM-v2-Pro-4B` consumes synchronized raw OHLCV tensors (`Target 1H/15M` + `BTCUSDT 1H/15M`) alongside text. Please run it via [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console) Web Workbench or Python SDK rather than bare text-only `transformers.pipeline`.

### Option 1: Launch the Full Web Workbench (`MobiusDM-Console`)

```bash
git clone https://github.com/MobiusQuant/MobiusDM-Console.git
cd MobiusDM-Console
pip install -e ".[gpu]"

MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B python app.py
# Open http://localhost:8080 — BTCUSDT macro context is fetched automatically
```

### Option 2: Direct Python SDK

```python
from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, fetch_raw_ohlcv_bundle

engine = MobiusDMV2Engine.from_pretrained("MobiusQuant/MobiusDM-v2-Pro-4B", quant="bf16", device="auto")
bundle = fetch_raw_ohlcv_bundle("ETHUSDT", source="binance", include_btc=True)

result = engine.analyze(
    symbol="ETHUSDT",
    ohlcv_1h=candles_to_array(bundle["candles_1h"]),
    ohlcv_15m=candles_to_array(bundle["candles_15m"]),
    btc_1h=candles_to_array(bundle["btc_candles_1h"]),
    btc_15m=candles_to_array(bundle["btc_candles_15m"]),
    timestamp_utc=bundle["timestamp_utc"],
)

print(result["decision"])   # Parsed 21-field trade plan & 48H/12H calibrated probabilities
```

---

## Decision Tiers (`expected_net_r` Net of Fees)

| `action` | `expected_net_r` | `size_multiplier` | `side` | Execution Stance |
| :--- | :---: | :---: | :---: | :--- |
| `NO_TRADE` | `≤ +0.01R` | `0.0x` | `flat` | Stand aside / hold flat (insufficient net edge) |
| `LIGHT` | `+0.01R ~ +0.05R` | `0.5x` | `long` / `short` | Light starter entry with hard bracket orders |
| `PASS` | `+0.05R ~ +0.10R` | `1.0x` | `long` / `short` | Standard confirmed entry with synchronized SL/TP |
| `STRONG` | `≥ +0.10R` | `1.5x` | `long` / `short` | High-conviction entry with strict stop discipline |

---

## Roadmap

- **`v2-Lite` (Released)**: Single-coin pure raw K-line Deep-Think (`65` soft tokens), broad continuous probability calibration.
- **`v2-Pro` (This Release)**: Target + BTC dual-stream macro-aware Deep-Think (`97` soft tokens), high-selectivity trade filtering.
- **Next Phase (In Active Development)**: **Indicator Expert Mode** & next-generation dynamic risk-reward / liquidation-guardrail foundation models.

---

## Disclaimer & License

- **Research & Educational Use Only**: `MobiusDM-v2-Pro-4B` and all outputs are intended strictly for quantitative research and education. Historical out-of-sample results do not guarantee future performance. Not financial advice.
- **License**: Released under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). Base model weights derived from `Qwen/Qwen3-4B-Base`.

```bibtex
@misc{mobiusdm2026v2pro,
  title  = {MobiusDM-v2-Pro-4B: End-to-End Target + BTC Raw K-Line Deep-Think Quantitative Research Model},
  author = {MobiusQuant},
  year   = {2026},
  url    = {https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B}
}
```
