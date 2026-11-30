# MobiusDM Console

<p align="center">
  <strong>Open-Source Full-Web Raw K-Line Deep-Think Quant Research Workbench for <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><code>MobiusDM-v2-Lite-4B</code></a></strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/Website-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="Website" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><img src="https://img.shields.io/badge/Hugging%20Face-MobiusDM--v2--Lite--4B-161b22?style=flat-square&logo=huggingface&logoColor=ffd21e" alt="Hugging Face" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-Join%20Community-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-Join%20Group-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="README_ZH.md">简体中文</a>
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

### Community & Updates

Join **MobiusQuant** to discuss local deployment, share benchmark & live-market observations, and get early access to our upcoming **Indicator Expert Mode**:

| Channel | Link | Focus |
| :--- | :--- | :--- |
| **Discord** | [Join MobiusQuant Discord](https://discord.com/invite/eYR75gBq6Z) | Technical support, deployment tips, quantitative research & strategy discussion |
| **Telegram** | [Join MobiusQuant Telegram](https://t.me/+QsEYULjEJB8wZmVk) | Real-time community chat, release alerts & open-source model updates |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | Official announcements, research highlights & Indicator Expert Mode previews |
| **Official Website** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | Market data APIs, indicator research & MobiusQuant ecosystem |

---

**`MobiusDM Console`** is an open-source Full-Web interactive quantitative research workbench built by **MobiusQuant** for [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B). Launch in one command, stream free live raw candlesticks with zero API keys, and receive a complete end-to-end Deep-Think trade assessment in **~30 seconds**:

1. **Interactive Candlesticks + Auto-Plotted Levels** — Built-in TradingView-style `1H` / `15M` charts with a searchable pair picker that automatically plots `Entry`, `Stop-Loss`, and `Take-Profit` lines as soon as a verdict locks.
2. **Real-Time Token-by-Token Reasoning & Analysis** — Watch reasoning and quantitative prose stream live from second 1, with instant one-click **English / Chinese** switching.
3. **Clear Human-Readable Verdicts + Dual-Horizon Win Rates** — Above-the-fold semantic verdict banner (`Stand Aside` / `Light Entry` / `Confirmed Entry` / `High-Conviction`) paired with calibrated 48H & 12H win-rate bars.

<p align="center">
  <img src="docs/assets/terminal_en.png" alt="MobiusDM Console Live Deep-Think Terminal" width="100%" />
</p>

---

## Core Capabilities & Highlights

- **~30 Seconds End-to-End Result with Live Streaming**: Completes full reasoning, concise report, and 21-field execution plan in **~30–34 seconds** natively on a single consumer GPU (`~12–15s` with vLLM; `<4s/coin` batched), streaming live from the very first second.
- **100% Full Web Experience (Zero CLI Friction)**: Manage everything in your browser—download & load weights from Hugging Face, switch between BF16 / 8-bit / 4-bit quantization, monitor & release GPU VRAM, analyze individual coins, and scan multi-symbol watchlists.
- **Pure Raw K-Line Perception (Single-Coin Ready)**: Pulls live `1H + 15M` raw OHLCV data directly from Binance / OKX—no external indicators, no BTC dependency, and disciplined `NO_TRADE` filtering for choppy low-edge markets.
- **Ready-to-Use REST/SSE APIs & Python SDK**: Exposes `/v1/analyze`, `/v1/analyze/stream`, and `/v1/watchlist/stream` alongside runnable webhook bot and historical replay scripts.

---

## Why Qwen3-4B (Instead of 8B+ / Larger Models)?

Many quantitative researchers and individual traders run models locally on consumer GPUs (`6 GB – 12 GB` VRAM) rather than high-VRAM enterprise servers. We deliberately chose **`Qwen3-4B`** instead of `8B+` models to **eliminate the hardware barrier with zero compromise on accuracy or analytical quality**:

- **Runs Anywhere**: Fits natively in `~8.4 GB` VRAM (BF16), `~5.2 GB` (8-bit), or as low as **`~3.5 GB` VRAM (4-bit NF4)**—easily runnable on everyday RTX 3060 / 4060 / 4070 GPUs or Apple Silicon Macs.
- **No Accuracy Trade-Off**: Achieves **`100.0%` probabilistic & mathematical consistency**, **`0.5756` ROC-AUC**, **`0.2351` Brier**, and **`+0.0624R` (`PF 1.105`)** on unseen 2026 market data—dramatically outperforming same-scale general 4B LLMs and classic rules.

| Precision (`quant`) | Peak VRAM | Recommended Hardware | Speed (`~1,170 tokens`) |
| :--- | :---: | :--- | :---: |
| **`bf16`** (default) | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **`~30–34s`** (native) / **`~12–15s`** (vLLM) |
| **`8bit`** | `~5.2 GB` | 8 GB GPUs (RTX 3060 / 4060 / 4070 Laptop) | `~40–50s` |
| **`4bit`** (NF4) | `~3.5 GB` | 6–8 GB consumer GPUs | `~38–48s` |
| **Apple Silicon / CPU** | `16 GB+` RAM | M1/M2/M3/M4 Macs or multi-core CPU | Supported natively |

---

## Blind Out-of-Sample Benchmark (`MobiusDM-Bench-2026`)

This repository ships the public reproducible benchmark **`MobiusDM-Bench-2026`** ([`benchmarks/mobiusdm_bench_2026.npz`](benchmarks/mobiusdm_bench_2026.npz), `1.17 MB`, **`N = 200` strictly unseen 2026 real crypto snapshots across `80` pairs**, `2026-01-04 .. 2026-10-26`) and evaluation script [`benchmarks/run_benchmark.py`](benchmarks/run_benchmark.py).

All models and rules below were evaluated on the **exact same 200 unseen 2026 bars** under identical `1.5 ATR` SL / `1:1.5` TP and round-trip fee rules:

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

- **Clear Edge Over Same-Scale General 4B LLMs**: Zero-shot `Qwen/Qwen3-4B` breaks probability monotonicity on `68%` of bars, contradicts its own math on `86%` of bars, scores `0.4685` ROC-AUC, and loses `-0.1764R` (`PF 0.744`). `MobiusDM-v2-Lite-4B` leads by **`+10.71` AUC points** with **`100.0%`** probabilistic & mathematical consistency.
- **Effective `NO_TRADE` Risk Filtering (`+0.0741R` Separation)**: Filters `161/200` (`80.5%`) noisy setups (`-0.0117R`, `PF 0.981`) and focuses on `39` selective setups yielding **`+0.0624R` (`43.59%` WR, `PF 1.105`)**, outperforming every classic rule baseline and unfiltered execution.

```bash
# Reproduce every number locally
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B \
  --baseline-llm Qwen/Qwen3-4B
```

---

## Quick Start

### Option 1: Launch Locally

```bash
git clone https://github.com/MobiusQuant/MobiusDM-Console.git
cd MobiusDM-Console
pip install -e ".[gpu]"
# Optional: for 6–8 GB GPUs using 4-bit / 8-bit quantization:
# pip install -e ".[gpu,quant]"

# Open http://localhost:8080 (or omit env var to load weights from the Models tab)
MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
```

### Option 2: Docker Compose

```bash
docker compose -f docker/docker-compose.yml up mobiusdm-console-cuda   # NVIDIA CUDA GPU
docker compose -f docker/docker-compose.yml up mobiusdm-console-rocm   # AMD ROCm GPU
```

### 3 Built-In Web Views

| View | Core Experience |
| :--- | :--- |
| **01 · Terminal** | Searchable pair picker, TradingView candlestick chart (`1H`/`15M`) with auto-plotted `Entry / SL / TP` lines, above-the-fold 48H & 12H win-rate bars, human-readable verdict banner, and live EN/ZH token-by-token reasoning stream. |
| **02 · Watchlist** | Sequential multi-symbol scanning with live summary table; click **Inspect** on any row to jump straight into its full chart and reasoning trace. |
| **03 · Models & API** | One-click download or local weight loading, `BF16` / `8-bit` / `4-bit` selection, live GPU VRAM telemetry, unload control, and copyable API snippets. |

**Chinese Live View & In-Browser Model Manager:**

<p align="center">
  <img src="docs/assets/terminal_zh.png" alt="MobiusDM Console Chinese Live View" width="49%" />
  <img src="docs/assets/models_manager.png" alt="MobiusDM Console Model Manager & API Reference" width="49%" />
</p>

### Runnable Examples & API (`examples/` & `/docs`)

Visit `http://localhost:8080/docs` while running for interactive REST & SSE API docs, or try the ready-made scripts:

- **[`examples/01_python_sdk_live_binance.py`](examples/01_python_sdk_live_binance.py)** — 10-line live streaming inference from Binance / OKX (no API key)
- **[`examples/02_hourly_watchlist_bot.py`](examples/02_hourly_watchlist_bot.py)** — 1h candle-close multi-symbol scanner with Discord / Feishu / Slack webhooks
- **[`examples/05_rolling_replay_eval.py`](examples/05_rolling_replay_eval.py)** — Strict zero-lookahead historical rolling replay & 48h `1:1.5` R evaluation

---

## Roadmap

- **Current Release (`v2-Lite` — Pure Raw K-Line Mode)**: End-to-end single-coin raw OHLCV reasoning with zero external indicators, ~30s local inference, and full Web workbench (`MobiusDM-Console`).
- **Next Phase (In Active Development — Indicator Expert Mode)**: We are actively building the **Indicator Expert Mode**, introducing specialized quantitative indicator experts on top of our pure K-line foundation to enable multi-perspective confluence analysis, customizable strategy styles, and richer market regime coverage.

---

## Disclaimer & License

- **Research & Educational Use Only**: `MobiusDM Console` and `MobiusDM-v2-Lite-4B` are open-source quantitative research tools. Historical out-of-sample results do not guarantee future performance. Not financial advice.
- **License**: Released under the [Apache License 2.0](LICENSE).
