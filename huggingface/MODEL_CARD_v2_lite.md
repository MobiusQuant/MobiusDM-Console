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
  - deep-think
  - reasoning
  - crypto
  - qwen3
  - mobiusdm
---

# MobiusDM-v2-Lite-4B

<p align="center">
  <strong>End-to-End Raw K-Line Deep-Think Quantitative Research Model (Single-Coin <code>v2-Lite</code>)</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/Website-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="Website" /></a>
  <a href="https://github.com/MobiusQuant/mobiusdm-console"><img src="https://img.shields.io/badge/GitHub-mobiusdm--console-161b22?style=flat-square&logo=github&logoColor=ffffff" alt="GitHub" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-Join%20Community-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-Join%20Group-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B/blob/main/README_ZH.md">简体中文</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="#blind-out-of-sample-benchmark-mobiusdm-bench-2026">2026 Benchmark</a>
  &nbsp;·&nbsp;
  <a href="#roadmap">Roadmap</a>
  &nbsp;·&nbsp;
  <a href="#community--updates">Community</a>
</p>

> **About [MobiusQuant](https://www.mobiusquant.ai)** (`www.mobiusquant.ai`) — MobiusQuant is a quantitative AI research organization dedicated to **market data APIs**, **quantitative indicator research**, and **purpose-built trading foundation models**. Committed to open-source collaboration, we continuously update and release open trading models, reproducible benchmarks, and research workbenches for the community.

---

## MobiusDM v2 Open-Weights Family

| Model | Input Modality | Soft Tokens | Best Fit | 2026 Blind OOS Highlight (`N = 200`, 80 Pairs) |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B)** *(This Model)* | Single-coin raw `1H + 15M` OHLCV | `65` (`0.99 MB`) | Zero-dependency single-coin ranking & broad probability calibration | **`0.5756` Mean AUC · `0.2351` Brier** · `39` active (`+0.0624R`, `PF 1.105`) |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B)** *(New)* | **Target + BTC** dual-stream raw `1H + 15M` OHLCV | `97` (`2.42 MB`) | High-selectivity altcoin / cross-asset filtering & BTC macro alignment | **`26` active (`13.0%`) · `+0.2208R` · `50.0%` WR · `PF 1.417` · `+0.2801R` Filter Edge** |

Both models run natively in [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console) (`v1.1.0+`) with one-click switching in the browser.

### Community & Updates

Join **MobiusQuant** to discuss local deployment, share benchmark & live-market observations, and get early access to our upcoming **Indicator Expert Mode**:

| Channel | Link | Focus |
| :--- | :--- | :--- |
| **Discord** | [Join MobiusQuant Discord](https://discord.com/invite/eYR75gBq6Z) | Technical support, deployment tips, quantitative research & strategy discussion |
| **Telegram** | [Join MobiusQuant Telegram](https://t.me/+QsEYULjEJB8wZmVk) | Real-time community chat, release alerts & open-source model updates |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | Official announcements, research highlights & Indicator Expert Mode previews |
| **Official Website** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | Market data APIs, indicator research & MobiusQuant ecosystem |

---

**`MobiusDM-v2-Lite-4B`** is an open-source 4B multimodal quantitative reasoning model trained directly on **pure raw multi-timeframe candlesticks (`1H` + `15M` OHLCV)**. Without relying on any external technical indicators or cross-asset context, it delivers a complete, structured quantitative trade assessment in **~30 seconds**:

1. **Transparent Step-by-Step Reasoning (`<mobius_think>`)** — Evaluates market structure, volume-price behavior, volatility cost, dual-horizon probabilities, and net expected return before deciding.
2. **Concise Quantitative Brief (`<mobiusdm_report>`)** — Summarizes key market regimes, calibrated 48H & 12H win rates, standard bracket levels, and risk discipline.
3. **Structured Execution Plan (`<decision_json>`)** — Outputs a clean, self-consistent 21-field JSON plan with action tier (`NO_TRADE` / `LIGHT` / `PASS` / `STRONG`), direction, sizing, Stop-Loss, Take-Profit, and calibrated win probabilities.

---

## Core Capabilities & Highlights

- **~30 Seconds End-to-End Deep-Think**: Generates full multi-step reasoning, quantitative report, and 21-field structured decision in **~30 seconds** (`~34s` native BF16 on a single consumer GPU; `~12–15s` with inference engines like vLLM; `<4s/coin` batched), with **real-time token-by-token streaming** from the very first second.
- **Pure Raw K-Line Perception (Single-Coin Ready)**: Works directly on raw `1H` + `15M` OHLCV candles of any single asset—no external indicator preprocessing and no BTC dependency required. Scale-invariant across price magnitudes.
- **Calibrated Dual-Horizon Win Rates & Disciplined Risk Filtering**: Predicts monotonic win probabilities across both **48H** (`1:1`, `1:1.5`, `1:2`) and **12H** (`1:1`, `1:1.5`) horizons, deducts estimated round-trip fee drag, and actively filters low-edge chop with `NO_TRADE` instead of over-trading.
- **Full Web Workbench Out of the Box**: Pair directly with [`mobiusdm-console`](https://github.com/MobiusQuant/mobiusdm-console) for interactive candlestick charts with auto-plotted Entry / SL / TP lines, live streaming prose in **English or Chinese**, multi-symbol watchlist scanning, and REST/SSE APIs.

---

## Why Qwen3-4B (Instead of 8B+ / Larger Models)?

Many quantitative researchers and individual traders run models locally on consumer GPUs (`6 GB – 12 GB` VRAM) rather than multi-GPU data-center servers. We deliberately chose **`Qwen3-4B`** as the foundation instead of `8B` or larger models to **eliminate the high-VRAM hardware barrier**:

- **Runs Anywhere**: Fits natively in `~8.4 GB` VRAM (BF16), `~5.2 GB` (8-bit), or as low as **`~3.5 GB` VRAM (4-bit NF4)**—easily runnable on everyday RTX 3060 / 4060 / 4070 laptops and desktops, or Apple Silicon Macs.
- **Zero Compromise on Accuracy & Analytical Quality**: Specialized end-to-end training on raw candlesticks allows this compact 4B model to deliver **`100.0%` structural/probabilistic self-consistency**, strong out-of-sample calibration (`0.5756` ROC-AUC, `0.2351` Brier), and clear positive net expectancy (`+0.0624R`, `PF 1.105`)—dramatically outperforming general-purpose 4B models and classic quantitative rules on unseen 2026 market data.

| Precision / Quantization | Approximate VRAM | Recommended Hardware | Speed (`~1,170 tokens`) |
| :--- | :---: | :--- | :---: |
| **BF16 (Native)** | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | `~30–34s` (native PyTorch) / `~12–15s` (vLLM) |
| **8-bit (`bitsandbytes`)** | `~5.2 GB` | 8 GB GPUs (RTX 3060 / 4060 / 4070 Laptop) | `~40–50s` |
| **4-bit NF4 (`bitsandbytes`)** | `~3.5 GB` | 6–8 GB consumer GPUs | `~38–48s` |
| **Apple Silicon (MPS) / CPU** | `16 GB+` RAM | M1/M2/M3/M4 Macs or multi-core CPU | Supported natively |

---

## Blind Out-of-Sample Benchmark (`MobiusDM-Bench-2026`)

We release a public reproducible benchmark — **`MobiusDM-Bench-2026`** ([`benchmarks/mobiusdm_bench_2026.npz`](https://github.com/MobiusQuant/mobiusdm-console/tree/main/benchmarks), `1.17 MB`, **`N = 200` strictly unseen 2026 real crypto snapshots across `80` pairs**, `2026-01-04 .. 2026-10-26`) with our one-command evaluation script [`benchmarks/run_benchmark.py`](https://github.com/MobiusQuant/mobiusdm-console/blob/main/benchmarks/run_benchmark.py).

All models and rules below were evaluated on the **exact same 200 unseen 2026 bars** under identical `1.5 ATR` stop-loss, `1:1.5` primary take-profit, and round-trip fee rules:

| Model / Strategy (`N = 200` Blind OOS, 80 Pairs) | 21-Key JSON | Monotonic Probs | Self-Consistent | Mean ROC-AUC | Brier ↓ | Active Trades (`n`) | Active Mean Net R | Active PF |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MobiusDM-v2-Lite-4B` (Ours)** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.5756`** | **`0.2351`** | `39` (`19.5%`) | **`+0.0624R`** | **`1.105`** |
| `MobiusDM-v2-Lite-4B` *(No Filter Ablation)* | `100.0%` | `100.0%` | `100.0%` | `0.5756` | `0.2351` | `200` (`100%`) | `+0.0028R` | `1.004` |
| `Qwen/Qwen3-4B` *(Zero-Shot Direct)* | `77.5%` | `32.0%` | `14.0%` | `0.4685` | `0.2862` | `155` | `-0.1764R` | `0.744` |
| `Qwen/Qwen3-4B` *(Zero-Shot Thinking, 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | — | `0` | — | — |
| Always-Long *(1:1.5 Unfiltered)* | — | — | — | — | — | `200` | `-0.0741R` | `0.885` |
| Always-Short *(1:1.5 Unfiltered)* | — | — | — | — | — | `200` | `+0.0028R` | `1.004` |
| 24H Momentum Follow | — | — | — | — | — | `200` | `-0.1151R` | `0.828` |
| 24H Range Mean-Reversion | — | — | — | — | — | `200` | `-0.0086R` | `0.986` |
| 24H Range Fade *(Top/Bot 25% Filter)* | — | — | — | — | — | `91` | `-0.0537R` | `0.916` |

*\*`Qwen3-4B (Thinking)` exhausted the 1,536-token budget inside unstructured reasoning without producing `<decision_json>`, while `MobiusDM-v2-Lite-4B` completes all 3 stages cleanly in ~1,176 tokens (`100.0%` completion).*

- **Clear Edge Over Same-Scale General 4B LLMs**: Given the exact same market data and rules, zero-shot `Qwen/Qwen3-4B` breaks probability monotonicity on `68%` of bars, contradicts its own math on `86%` of bars, scores `0.4685` ROC-AUC, and loses `-0.1764R` (`PF 0.744`). `MobiusDM-v2-Lite-4B` leads by **`+10.71` AUC points** with **`100.0%`** probabilistic & mathematical consistency.
- **Effective `NO_TRADE` Filtering (`+0.0741R` Separation)**: Actively filters out `161/200` (`80.5%`) noisy setups (`-0.0117R`, `PF 0.981`) and focuses on `39` higher-conviction setups delivering **`+0.0624R`** (`43.59%` win rate at `1:1.5`, **`PF 1.105`**)—outperforming every classic rule baseline and unfiltered execution.

```bash
# Reproduce every number locally
git clone https://github.com/MobiusQuant/mobiusdm-console.git && cd mobiusdm-console
python benchmarks/run_benchmark.py --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B --baseline-llm Qwen/Qwen3-4B
```

---

## Quick Start

> [!NOTE]
> Because `MobiusDM-v2-Lite-4B` reads raw OHLCV candle tensors directly alongside text, please run it via the official [`mobiusdm-console`](https://github.com/MobiusQuant/mobiusdm-console) Web Workbench or Python SDK rather than bare text-only `transformers.pipeline`.

### Option 1: Launch the Full Web Workbench (`mobiusdm-console`)

```bash
git clone https://github.com/MobiusQuant/mobiusdm-console.git
cd mobiusdm-console
pip install -e ".[gpu]"

MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
# Open http://localhost:8080 in your browser
```

### Option 2: Direct Python SDK

```python
from mobiusdm_console.engine import MobiusDMV2Engine
from mobiusdm_console.market_data import candles_to_array, fetch_raw_ohlcv_bundle

engine = MobiusDMV2Engine.from_pretrained("MobiusQuant/MobiusDM-v2-Lite-4B", quant="bf16", device="auto")
bundle = fetch_raw_ohlcv_bundle("ETHUSDT", source="binance", include_btc=False)

result = engine.analyze(
    symbol="ETHUSDT",
    ohlcv_1h=candles_to_array(bundle["candles_1h"]),
    ohlcv_15m=candles_to_array(bundle["candles_15m"]),
    timestamp_utc=bundle["timestamp_utc"],
)

print(result["decision"])   # Parsed 21-field trade plan & 48H/12H win probabilities
```

---

## Output Format & Example

### Decision Tiers (`expected_net_r` Net of Fees)

| `action` | `expected_net_r` | `size_multiplier` | `side` | Execution Stance |
| :--- | :---: | :---: | :---: | :--- |
| `NO_TRADE` | `≤ +0.01R` | `0.0x` | `flat` | Stand aside / hold flat (insufficient net edge) |
| `LIGHT` | `+0.01R ~ +0.05R` | `0.5x` | `long` / `short` | Light starter entry with hard bracket orders |
| `PASS` | `+0.05R ~ +0.10R` | `1.0x` | `long` / `short` | Standard confirmed entry with synchronized SL/TP |
| `STRONG` | `≥ +0.10R` | `1.5x` | `long` / `short` | High-conviction entry with strict stop discipline |

### Example Output (English View via `mobiusdm-console`)

*(Underlying reasoning tokens are natively trained in Chinese; `mobiusdm-console` renders real-time lossless English output while preserving every model number verbatim.)*

```text
<mobius_think>
• 24h range percentile 67.5% (mid-24h consolidation range), divergent 6h/24h range-bound chop, vol ratio 1.49 (elevated short-term volume).
• Single-coin mode: 24h ATR 1.30%, 1.5ATR stop 1.95%, fee drag 0.053R.
• 6h expected drift -0.160ATR, 48h 1:1.5 Long/Short 35.31%/41.00% (monotonicity verified), implied EV Long/Short -0.1601R/+0.0016R.
• 12h 1:1.5 Long/Short 30.71%/38.71%, favored side: SHORT, 12h and 48h horizons aligned.
• favored side: SHORT, net EV +0.0016R, (<= +0.01R floor -> Stand Aside 0.0x).
• TP 3078.50/SL 3242.00 bracket locked; Verified verdict: Stand Aside, stance FLAT, size 0.0x confirmed consistent.
</mobius_think>

<mobiusdm_report>
Multi-Timeframe Raw OHLCV & Volatility: ETHUSDT latest 1h close 3180.00, 24h change +1.34%, 6h change -0.70% (24h range pos 67.5%), 24h ATR 1.30%, 6h/72h vol ratio 1.49, last 1h body +15.4%, recent 1h (15m) change +0.18%; projected 6h drift -0.160ATR, projected 24h log-vol ratio +0.200 (24h volatility expected to expand).

48H & 12H Dual-Horizon Monotonic Probabilities: 48h Long/Short monotonic win rates: 1:1=45.19%/51.27%, 1:1.5=35.31%/41.00%, 1:2=28.11%/34.21%; 12h short-horizon Long/Short win rates: 1:1=43.03%/48.80%, 1:1.5=30.71%/38.71%; After deducting fee/slippage drag 0.053R, favored side SHORT, primary benchmark 1:1.5, calibrated win prob 41.00%, expected net R +0.0016R.

Standard Bracket Geometry & Cost: Reference entry 3180.00, standard 1.5ATR stop 3242.00(1.95%), 1:1.5 target 3078.50(3.19%), round-trip fee drag 0.053R.

Risk Assessment & Execution Discipline: expected net R +0.0016R lacks sufficient positive edge after costs; verdict: Stand Aside (Hold Flat), execution stance FLAT, position sizing 0.0x. Stay flat and wait for a clearer asymmetric setup.
</mobiusdm_report>

<decision_json>
{
  "action": "NO_TRADE",
  "side": "flat",
  "candidate_side": "short",
  "size_multiplier": 0.0,
  "best_rr_tier": 1.5,
  "best_win_prob": 0.41,
  "expected_net_r": 0.0016,
  "sl_pct": 1.95,
  "tp_pct": 3.19,
  "sl_price": 3242.0,
  "tp_price": 3078.5,
  "p_long_1r": 0.4519,
  "p_short_1r": 0.5127,
  "p_long_15r": 0.3531,
  "p_short_15r": 0.41,
  "p_long_2r": 0.2811,
  "p_short_2r": 0.3421,
  "p12h_long_1r": 0.4303,
  "p12h_short_1r": 0.488,
  "p12h_long_15r": 0.3071,
  "p12h_short_15r": 0.3871
}
</decision_json>
```

---

## Roadmap

- **Current Release (`v2-Lite` — Pure Raw K-Line Mode)**: End-to-end single-coin raw OHLCV reasoning with zero external indicators, ~30s local inference, and full Web workbench (`mobiusdm-console`).
- **Next Phase (In Active Development — Indicator Expert Mode)**: We are actively building the **Indicator Expert Mode**, introducing specialized quantitative indicator experts on top of our pure K-line foundation to enable multi-perspective confluence analysis, customizable strategy styles, and richer market regime coverage.

---

## Disclaimer & License

- **Research & Educational Use Only**: `MobiusDM-v2-Lite-4B` and all outputs are intended strictly for quantitative research and education. Historical out-of-sample results do not guarantee future performance. Not financial advice.
- **License**: Released under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). Base model weights derived from `Qwen/Qwen3-4B-Base`.

```bibtex
@misc{mobiusdm2026v2lite,
  title  = {MobiusDM-v2-Lite-4B: End-to-End Raw K-Line Deep-Think Quantitative Research Model},
  author = {MobiusQuant},
  year   = {2026},
  url    = {https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B}
}
```
