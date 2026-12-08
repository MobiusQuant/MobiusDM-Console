# MobiusDM Console

<p align="center">
  <strong>Open-Source Full-Web Raw K-Line Deep-Think Quant Research Workbench for the <a href="https://huggingface.co/MobiusQuant"><code>MobiusDM-v2</code></a> Open-Weights Family (<a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><code>v2-Lite-4B</code></a> &amp; <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B"><code>v2-Pro-4B</code></a>)</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/Website-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="Website" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><img src="https://img.shields.io/badge/Hugging%20Face-v2--Lite--4B-161b22?style=flat-square&logo=huggingface&logoColor=ffd21e" alt="MobiusDM-v2-Lite-4B" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B"><img src="https://img.shields.io/badge/Hugging%20Face-v2--Pro--4B-161b22?style=flat-square&logo=huggingface&logoColor=2dd4bf" alt="MobiusDM-v2-Pro-4B" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-Join%20Community-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-Join%20Group-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="README_ZH.md">简体中文</a>
  &nbsp;·&nbsp;
  <a href="#mobiusdm-v2-open-weights-family">v2 Model Family</a>
  &nbsp;·&nbsp;
  <a href="#blind-out-of-sample-benchmark-mobiusdm-bench-2026">2026 Benchmark</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="#roadmap">Roadmap</a>
  &nbsp;·&nbsp;
  <a href="#community--updates">Community</a>
</p>

> **About [MobiusQuant](https://www.mobiusquant.ai)** (`www.mobiusquant.ai`) — MobiusQuant is a quantitative AI research organization dedicated to **market data APIs**, **quantitative indicator research**, and **purpose-built trading foundation models**. Committed to open-source collaboration, we continuously update and release open trading models, reproducible benchmarks, and research workbenches for the community.

---

## MobiusDM v2 Open-Weights Family

`MobiusDM Console` (`v1.1.0`) supports **one-click in-browser switching** across both Apache-2.0 open-weights models in the `MobiusDM-v2` 4B family:

| Model | Input Modality | Soft Tokens | Best Fit | 2026 Blind OOS Highlight (`N = 200`, 80 Pairs) |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B)** | Single-coin raw `1H + 15M` OHLCV | `65` (`0.99 MB`) | Zero-dependency single-coin ranking & continuous probability calibration | **`0.5756` Mean AUC** · **`0.2351` Brier** · `39` active (`+0.0624R`, `PF 1.105`) |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B)** *(NEW)* | **Target + BTC** dual-stream raw `1H + 15M` OHLCV | `97` (`2.42 MB`) | **High-selectivity altcoin / cross-asset filtering & BTC macro alignment** | **`26` active (`13.0%`) · `+0.2208R` · `50.0%` WR · `PF 1.417` · `+0.2801R` Filter Edge** |

When **`MobiusDM-v2-Pro-4B`** is loaded, `MobiusDM Console` automatically fetches synchronized `BTCUSDT 1H + 15M` raw candlesticks alongside any selected trading pair—zero extra configuration required. Browse all weights together in the [Hugging Face `MobiusDM v2 Open-Weights Family` Collection](https://huggingface.co/collections/MobiusQuant/mobiusdm-v2-open-weights-family-6b1762153a5a1e9864a21f22).

---

### Community & Updates

Join **MobiusQuant** to discuss local deployment, share benchmark & live-market observations, and get early access to our upcoming **Indicator Expert Mode**:

| Channel | Link | Focus |
| :--- | :--- | :--- |
| **Discord** | [Join MobiusQuant Discord](https://discord.com/invite/eYR75gBq6Z) | Technical support, deployment tips, quantitative research & strategy discussion |
| **Telegram** | [Join MobiusQuant Telegram](https://t.me/+QsEYULjEJB8wZmVk) | Real-time community chat, release alerts & open-source model updates |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | Official announcements, research highlights & Indicator Expert Mode previews |
| **Official Website** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | Market data APIs, indicator research & MobiusQuant ecosystem |

---

**`MobiusDM Console`** is an open-source Full-Web interactive quantitative research workbench built by **MobiusQuant** for [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) and [`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B). Launch in one command, stream free live raw candlesticks with zero API keys, and receive a complete end-to-end Deep-Think trade assessment in **~30–34 seconds**:

1. **Interactive Candlesticks + Auto-Plotted Levels** — Built-in TradingView-style `1H` / `15M` charts with a searchable pair picker that automatically plots `Entry`, `Stop-Loss`, and `Take-Profit` lines as soon as a verdict locks.
2. **Real-Time Token-by-Token Reasoning & Analysis** — Watch reasoning and quantitative prose stream live from second 1, with instant one-click **English / Chinese** switching.
3. **Clear Human-Readable Verdicts + Dual-Horizon Win Rates** — Above-the-fold semantic verdict banner (`Stand Aside` / `Light Entry` / `Confirmed Entry` / `High-Conviction`) paired with calibrated 48H & 12H win-rate bars.

<p align="center">
  <img src="docs/assets/terminal_en.png" alt="MobiusDM Console Live Deep-Think Terminal" width="100%" />
</p>

---

## Core Capabilities & Highlights

- **~30–34 Seconds End-to-End Result with Live Streaming**: Completes full 6-step reasoning, concise report, and 21-field execution plan in **~30–34 seconds** natively on a single consumer GPU (`~12–15s` with vLLM), streaming live from the very first second.
- **100% Full Web Experience (Zero CLI Friction)**: Manage everything in your browser—download, load, or hot-switch between **`v2-Lite-4B`** and **`v2-Pro-4B`** from Hugging Face, select BF16 / 8-bit / 4-bit quantization, monitor & release GPU VRAM, analyze individual coins, and scan multi-symbol watchlists.
- **Pure Raw K-Line Perception (Single-Coin or Target + BTC)**: Pulls live `1H + 15M` raw OHLCV data directly from Binance / OKX—zero external indicators, automatic synchronized `BTCUSDT` macro context for `v2-Pro-4B`, and disciplined `NO_TRADE` filtering for choppy low-edge markets.
- **Ready-to-Use REST/SSE APIs & Python SDK**: Exposes `/v1/analyze`, `/v1/analyze/stream`, and `/v1/watchlist/stream` alongside runnable webhook bot and historical replay scripts.

---

## Why Qwen3-4B (Instead of 8B+ / Larger Models)?

Many quantitative researchers and individual traders run models locally on consumer GPUs (`6 GB – 12 GB` VRAM) rather than high-VRAM enterprise servers. We deliberately chose **`Qwen3-4B`** instead of `8B+` models to **eliminate the hardware barrier with zero compromise on analytical discipline**:

- **Runs Anywhere**: Both `v2-Lite-4B` and `v2-Pro-4B` fit natively in `~8.4 GB` VRAM (BF16), `~5.2 GB` (8-bit), or as low as **`~3.5 GB` VRAM (4-bit NF4)**—easily runnable on everyday RTX 3060 / 4060 / 4070 GPUs or Apple Silicon Macs.
- **Purpose-Built Precision**: Dramatically outperforms same-scale general 4B LLMs and classic rules on strictly unseen 2026 market data across both continuous calibration (`v2-Lite-4B`: `0.5756` AUC, `+0.0624R`) and high-selectivity BTC-aligned trade filtering (`v2-Pro-4B`: `+0.2208R`, `50.0%` WR, `PF 1.417`).

| Precision (`quant`) | Peak VRAM | Recommended Hardware | Speed (`~1,180 tokens`) |
| :--- | :---: | :--- | :---: |
| **`bf16`** (default) | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **`~30–34s`** (native) / **`~12–15s`** (vLLM) |
| **`8bit`** | `~5.2 GB` | 8 GB GPUs (RTX 3060 / 4060 / 4070 Laptop) | `~40–50s` |
| **`4bit`** (NF4) | `~3.5 GB` | 6–8 GB consumer GPUs | `~38–48s` |
| **Apple Silicon / CPU** | `16 GB+` RAM | M1/M2/M3/M4 Macs or multi-core CPU | Supported natively |

---

## Blind Out-of-Sample Benchmark (`MobiusDM-Bench-2026`)

This repository ships the public reproducible benchmark **`MobiusDM-Bench-2026`** (`v1.1`, [`benchmarks/mobiusdm_bench_2026.npz`](benchmarks/mobiusdm_bench_2026.npz), `1.59 MB`, **`N = 200` strictly unseen 2026 real crypto snapshots across `80` pairs**, `2026-01-04 .. 2026-10-26`, bundled with bit-exact causal `BTCUSDT 1H + 15M` raw OHLCV) and evaluation script [`benchmarks/run_benchmark.py`](benchmarks/run_benchmark.py).

All models and rules below were evaluated on the **exact same 200 unseen 2026 bars** under identical `1.5 ATR` SL / `1:1.5` TP and round-trip fee rules:

| Model / Strategy (`N = 200` Blind OOS, 80 Pairs) | 21-Key JSON | Monotonic Probs | Self-Consistent | Brier ↓ | Active Trades (`n`) | Active Mean Net R | Active WR | Active PF | Filter Edge |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B) (Ours, Target+BTC)** | **`100.0%`** | **`100.0%`** | `99.0%` | `0.2368` | **`26` (`13.0%`)** | **`+0.2208R`** | **`50.00%`** | **`1.417`** | **`+0.2801R`** |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) (Ours, Single-Coin)** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.2351`** | `39` (`19.5%`) | `+0.0624R` | `43.59%` | `1.105` | `+0.0741R` |
| `MobiusDM-v2-Lite-4B` *(No Filter Ablation)* | `100.0%` | `100.0%` | `100.0%` | `0.2351` | `200` (`100%`) | `+0.0028R` | `41.50%` | `1.004` | — |
| `Qwen/Qwen3-4B` *(Zero-Shot Direct)* | `77.5%` | `32.0%` | `14.0%` | `0.2862` | `155` | `-0.1764R` | `34.84%` | `0.744` | — |
| `Qwen/Qwen3-4B` *(Zero-Shot Thinking, 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | `0` | — | — | — | — |
| Always-Long *(1:1.5 Unfiltered)* | — | — | — | — | `200` | `-0.0741R` | `39.00%` | `0.885` | — |
| Always-Short *(1:1.5 Unfiltered)* | — | — | — | — | `200` | `+0.0028R` | `41.50%` | `1.004` | — |
| 24H Momentum Follow | — | — | — | — | `200` | `-0.1151R` | `37.00%` | `0.828` | — |
| 24H Range Mean-Reversion | — | — | — | — | `200` | `-0.0086R` | `41.50%` | `0.986` | — |
| 24H Range Fade *(Top/Bot 25% Filter)* | — | — | — | — | `91` | `-0.0537R` | `39.56%` | `0.916` | `-0.0316R` |

*\*`Qwen3-4B (Thinking)` exhausted the 1,536-token budget inside unstructured reasoning without producing `<decision_json>`, while both `MobiusDM-v2` 4B models complete all 3 stages cleanly in ~1,180 tokens (`100.0%` 21-key JSON completion).*

- **How to Choose Between `v2-Lite-4B` and `v2-Pro-4B`**:
  - **`MobiusDM-v2-Lite-4B`** excels at **continuous full-market probability ranking** (`0.5756` full-sample 10-head ROC-AUC, `0.2351` Brier, `100%` 4-way anti-shortcut refusal) with zero BTC dependency.
  - **`MobiusDM-v2-Pro-4B`** excels at **high-selectivity BTC-aligned trade filtering**—filtering `174/200` (`87.0%`) negative-expectancy bars (`-0.0593R`, `PF 0.908`) to focus on `26` selective entries yielding **`+0.2208R` (`50.0%` WR, `PF 1.417`, `+0.2801R` filter edge)** with `0 / 64` shortcut bypasses (full-sample 10-head AUC across all 200 bars including clustered `NO_TRADE` bars is `0.4903`, sampling SE `±0.041`; see [`benchmarks/benchmark_results_2026.json`](benchmarks/benchmark_results_2026.json) for full directional & stress-test breakdowns).

```bash
# Reproduce v2-Lite-4B + Qwen3-4B baseline
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B \
  --baseline-llm Qwen/Qwen3-4B

# Reproduce v2-Pro-4B (Target + BTC dual-stream, appends to JSON with --resume)
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Pro-4B \
  --batch-size 4 --resume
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

# Launch with v2-Pro-4B (Target + BTC macro context, auto-fetched):
MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B python app.py

# Or launch with v2-Lite-4B (Single-coin zero-dependency mode):
# MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
# Or run `python app.py` and switch models anytime inside the Models view at http://localhost:8080
```

### Option 2: Docker Compose

```bash
# Override MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B if desired
docker compose -f docker/docker-compose.yml up mobiusdm-console-cuda   # NVIDIA CUDA GPU
docker compose -f docker/docker-compose.yml up mobiusdm-console-rocm   # AMD ROCm GPU
```

### 3 Built-In Web Views

| View | Core Experience |
| :--- | :--- |
| **01 · Terminal** | Searchable pair picker, TradingView candlestick chart (`1H`/`15M`) with auto-plotted `Entry / SL / TP` lines, automatic `+BTC` sync badge when running `v2-Pro`, above-the-fold 48H & 12H win-rate bars, human-readable verdict banner, and live EN/ZH token-by-token reasoning stream. |
| **02 · Watchlist** | Sequential multi-symbol scanning with live summary table; click **Inspect** on any row to jump straight into its full chart and reasoning trace. |
| **03 · Models & API** | One-click download or hot-switch between **`MobiusDM-v2-Lite-4B`** and **`MobiusDM-v2-Pro-4B`** (plus local checkpoints), `BF16` / `8-bit` / `4-bit` selection, live GPU VRAM telemetry, unload control, and copyable API snippets. |

**Chinese Live View & In-Browser Model Manager:**

<p align="center">
  <img src="docs/assets/terminal_zh.png" alt="MobiusDM Console Chinese Live View" width="49%" />
  <img src="docs/assets/models_manager.png" alt="MobiusDM Console Model Manager & API Reference" width="49%" />
</p>

### Runnable Examples & API (`examples/` & `/docs`)

Visit `http://localhost:8080/docs` while running for interactive REST & SSE API docs, or try the ready-made scripts (pass `--model MobiusQuant/MobiusDM-v2-Pro-4B` or `--model MobiusQuant/MobiusDM-v2-Lite-4B`—BTC context is detected automatically!):

- **[`examples/01_python_sdk_live_binance.py`](examples/01_python_sdk_live_binance.py)** — 10-line live streaming inference from Binance / OKX (no API key)
- **[`examples/02_hourly_watchlist_bot.py`](examples/02_hourly_watchlist_bot.py)** — 1h candle-close multi-symbol scanner with Discord / Feishu / Slack webhooks
- **[`examples/05_rolling_replay_eval.py`](examples/05_rolling_replay_eval.py)** — Strict zero-lookahead historical rolling replay & 48h `1:1.5` R evaluation

---

## Roadmap

- **`v2-Lite-4B` (Released)**: Single-coin pure raw K-line Deep-Think (`65` soft tokens), broad continuous probability calibration.
- **`v2-Pro-4B` (Released in `v1.1.0`)**: Target + BTC dual-stream macro-aware Deep-Think (`97` soft tokens), high-selectivity trade filtering & automatic BTC context sync in `MobiusDM-Console`.
- **Next Phase (In Active Development — Indicator Expert Mode)**: We are actively building the **Indicator Expert Mode**, introducing specialized quantitative indicator experts on top of our pure K-line foundation to enable multi-perspective confluence analysis, customizable strategy styles, and richer market regime coverage.

---

## Disclaimer & License

- **Research & Educational Use Only**: `MobiusDM Console`, `MobiusDM-v2-Lite-4B`, and `MobiusDM-v2-Pro-4B` are open-source quantitative research tools. Historical out-of-sample results do not guarantee future performance. Not financial advice.
- **License**: Released under the [Apache License 2.0](LICENSE).
