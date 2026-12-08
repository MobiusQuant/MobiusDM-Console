# MobiusDM Console

<p align="center">
  <strong>面向 <a href="https://huggingface.co/MobiusQuant"><code>MobiusDM-v2</code></a> 开源量化模型家族（<a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><code>v2-Lite-4B</code></a> &amp; <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B"><code>v2-Pro-4B</code></a>）的全 Web 裸 K 线深度思考工作台</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="官网" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><img src="https://img.shields.io/badge/Hugging%20Face-v2--Lite--4B-161b22?style=flat-square&logo=huggingface&logoColor=ffd21e" alt="MobiusDM-v2-Lite-4B" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B"><img src="https://img.shields.io/badge/Hugging%20Face-v2--Pro--4B-161b22?style=flat-square&logo=huggingface&logoColor=2dd4bf" alt="MobiusDM-v2-Pro-4B" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-%E5%8A%A0%E5%85%A5%E7%A4%BE%E7%BE%A4-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-%E5%8A%A0%E5%85%A5%E4%BA%A4%E6%B5%81%E7%BE%A4-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <a href="README.md">English</a>
  &nbsp;·&nbsp;
  <strong>简体中文</strong>
  &nbsp;·&nbsp;
  <a href="#mobiusdm-v2-开源模型家族">v2 模型家族</a>
  &nbsp;·&nbsp;
  <a href="#2026-严格盲测对比mobiusdm-bench-2026">2026 盲测对比</a>
  &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a>
  &nbsp;·&nbsp;
  <a href="#下一步规划">下一步规划</a>
  &nbsp;·&nbsp;
  <a href="#加入交流社群">加入社群</a>
</p>

> **关于 [MobiusQuant](https://www.mobiusquant.ai)**（`www.mobiusquant.ai`）—— MobiusQuant 专注于**行情数据接口、量化指标研究与专属交易大模型**等方向的前沿探索与工程落地。我们长期致力于开源共建，将持续迭代并更新我们的开源交易大模型、可复现评测基准与配套研究工具。

---

## MobiusDM v2 开源模型家族

`MobiusDM Console`（`v1.1.0`）原生支持在浏览器内**一键下载与热切换** `MobiusDM-v2` 4B 系列全部两款 Apache-2.0 开源权重：

| 模型版本 | 输入模态 | 软 Token 数 | 核心定位 | 2026 严格盲测亮点（`N = 200`，80 币种） |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B)** | 单币原始 `1H + 15M` 裸 K 线 | `65` (`0.99 MB`) | 零大盘依赖单币分析与全盘连续概率校准排序 | **`0.5756` 平均 AUC** · **`0.2351` Brier** · `39` 笔开仓（`+0.0624R`, `PF 1.105`） |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B)** *(NEW)* | **目标币种 + BTC 大盘**双流 `1H + 15M` 裸 K 线 | `97` (`2.42 MB`) | **高精选山寨/跨币种风控过滤与 BTC 宏观相对强弱共振** | **`26` 笔开仓 (`13.0%`) · `+0.2208R` · `50.0%` 胜率 · `PF 1.417` · `+0.2801R` 过滤区分度** |

当加载 **`MobiusDM-v2-Pro-4B`** 时，工作台会自动为任意选定币种同步拉取同时间戳的 `BTCUSDT 1H + 15M` 裸 K 线作为宏观语境，无需手动配置。也可在 [Hugging Face `MobiusDM v2 Open-Weights Family` 合集页](https://huggingface.co/collections/MobiusQuant/mobiusdm-v2-open-weights-family-6b1762153a5a1e9864a21f22) 一站式查看两款模型。

---

### 加入交流社群

欢迎加入 **MobiusQuant** 官方开源社区，与量化研究者及开发者交流本地部署、分享回测与实盘观察，并第一时间体验即将推出的**指标专家模式**：

| 官方渠道 | 直达入口 | 交流内容 |
| :--- | :--- | :--- |
| **Discord** | [加入 MobiusQuant Discord 社区](https://discord.com/invite/eYR75gBq6Z) | 本地部署答疑、量化研究探讨、策略反馈与版本共创 |
| **Telegram** | [加入 MobiusQuant Telegram 群组](https://t.me/+QsEYULjEJB8wZmVk) | 实时交流互动、模型更新推送与社区动态 |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | 官方发布公告、研究进展与「指标专家模式」抢先剧透 |
| **官方网站** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | 行情数据接口、量化指标研究与 MobiusQuant 生态总览 |

---

**`MobiusDM Console`** 是由 **MobiusQuant** 开源的全 Web 交互式量化推演工作台，专为 [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) 与 [`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B) 打造。只需一条命令启动浏览器，免 API Key 接入实时裸 K 线行情，**约 30–34 秒即可完成一次完整的端到端深度推演并自动标注风控挂单价位**：

1. **交互式 K 线看盘 + 自动挂单画线** —— 内置 TradingView 级 `1H` / `15M` 裸 K 线图与热门交易对下拉搜索，推演完成后自动在图表上标注入场参考位、止损线与止盈线。
2. **逐字实时流式思考与研判** —— 第 1 秒起即可观看模型展开深度思考与定量研判，支持一键切换**中文 / English** 实时展示。
3. **直观风控裁决 + 双周期胜率矩阵** —— 首屏呈现高对比度自然语言交易建议（观望空仓 / 轻仓试探 / 标准开仓 / 高信度加仓）与 48H / 12H 校准胜率分布。

<p align="center">
  <img src="docs/assets/terminal_zh.png" alt="MobiusDM Console 中文深度推演终端实拍" width="100%" />
</p>

---

## 核心功能与亮点

- **约 30–34 秒出完整结果，实时逐 Token 流式可见**：消费级单卡原生 BF16 **约 30–34 秒**即可完成全部 6 步深度思考、研报与 21 维交易计划（接入 vLLM 可压缩至 **12–15 秒**）。
- **100% 全 Web 交互，零命令行心智负担**：打开浏览器即可一站式完成 **`v2-Lite-4B`** / **`v2-Pro-4B`** 权重下载与热切换、BF16 / 8-bit / 4-bit 量化选择、显存监控与释放、单币深度推演及多币种批量巡检。
- **纯裸 K 线端到端分析（单币 / 目标+BTC 双模式）**：自动拉取 Binance / OKX 公开 `1H + 15M` 原始裸 K 线，零外部指标前置计算；运行 `v2-Pro-4B` 时自动同步拉取 `BTCUSDT` 宏观行情流，主动以 `NO_TRADE` 拦截低期望震荡行情。
- **内置标准 API 与 Python SDK**：同步提供 `/v1/analyze`、`/v1/analyze/stream`（SSE 流式）及多币巡检接口，并附带实盘推送机器人与历史滚动回放示例脚本，方便二次开发。

---

## 为什么选择 Qwen3-4B（而非 8B 或更大尺寸模型）？

我们非常重视开源模型在个人研究者与交易员本地设备上的实际可用性。因此 `v2-Lite-4B` 与 `v2-Pro-4B` 均采用 **`Qwen3-4B`** 轻量级基座，让普通消费级显卡即可本地畅跑，同时在专业量化能力上毫不妥协：

- **普通显卡即可本地流畅运行**：两款模型原生 BF16 均仅需 `~8.4 GB` 显存，8-bit 仅 `~5.2 GB`，4-bit 量化低至 **`~3.5 GB` 显存**（RTX 3060 / 4060 / 4070 或 Apple Silicon Mac 均可轻松运行）。
- **两款模型优势互补**：在 2026 严格未见盲测中，`v2-Lite-4B` 提供 **`0.5756` 全盘 AUC / `0.2351` Brier** 的连续校准能力，`v2-Pro-4B` 实现 **`+0.2208R` / `50.0%` 胜率 / `PF 1.417`** 的高精选风控表现，全面领先同尺寸通用大模型与传统量化规则。

| 精度模式 (`quant`) | 峰值显存 | 推荐硬件 | 单次完整推演耗时 |
| :--- | :---: | :--- | :---: |
| **`bf16`**（原生推荐） | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **约 30–34 秒**（原生）/ **12–15 秒**（vLLM） |
| **`8bit`** | `~5.2 GB` | 8 GB 显卡（RTX 3060 / 4060 / 4070 笔记本） | 约 40–50 秒 |
| **`4bit`** (NF4) | `~3.5 GB` | 6–8 GB 消费级显卡 | 约 38–48 秒 |
| **Apple Silicon / CPU** | `16 GB+` 内存 | M1/M2/M3/M4 Mac 或多核 CPU | 原生支持 |

---

## 2026 严格盲测对比（`MobiusDM-Bench-2026`）

本仓库内置公开可一键复现的盲测基准集 **`MobiusDM-Bench-2026`**（`v1.1`，[`benchmarks/mobiusdm_bench_2026.npz`](benchmarks/mobiusdm_bench_2026.npz)，`1.59 MB`，覆盖 **80 个交易对的 `N = 200` 条严格未见 `2026-01-04 .. 2026-10-26` 实盘切片**，现已附带位级严格对齐的因果 `BTCUSDT 1H + 15M` 原始 K 线）与评测脚本 [`benchmarks/run_benchmark.py`](benchmarks/run_benchmark.py)。

以下全部模型与经典策略均在**完全相同的 200 条未见 2026 K 线切片**、统一 `1.5 ATR` 止损 / `1:1.5` 主止盈与扣费规则下真机实测：

| 模型 / 策略（`N = 200` 严格盲测，80 币种） | 21 键 JSON | 概率单调率 | 逻辑自洽率 | Brier 校准 ↓ | 有效开仓 (`n`) | 放行净期望 R | 放行胜率 | 盈亏比 PF | 过滤区分度 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B)（本家族 · 目标+BTC）** | **`100.0%`** | **`100.0%`** | `99.0%` | `0.2368` | **`26` (`13.0%`)** | **`+0.2208R`** | **`50.00%`** | **`1.417`** | **`+0.2801R`** |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B)（本家族 · 单币独立）** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.2351`** | `39` (`19.5%`) | `+0.0624R` | `43.59%` | `1.105` | `+0.0741R` |
| `MobiusDM-v2-Lite-4B` *(关闭风控全开仓消融)* | `100.0%` | `100.0%` | `100.0%` | `0.2351` | `200` (`100%`) | `+0.0028R` | `41.50%` | `1.004` | — |
| `Qwen/Qwen3-4B` *(同尺寸通用直接模式)* | `77.5%` | `32.0%` | `14.0%` | `0.2862` | `155` | `-0.1764R` | `34.84%` | `0.744` | — |
| `Qwen/Qwen3-4B` *(同尺寸思考模式 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | `0` | — | — | — | — |
| 无过滤全做多 *(1:1.5)* | — | — | — | — | `200` | `-0.0741R` | `39.00%` | `0.885` | — |
| 无过滤全做空 *(1:1.5)* | — | — | — | — | `200` | `+0.0028R` | `41.50%` | `1.004` | — |
| 24H 动量跟随 | — | — | — | — | `200` | `-0.1151R` | `37.00%` | `0.828` | — |
| 24H 区间均值回归 | — | — | — | — | `200` | `-0.0086R` | `41.50%` | `0.986` | — |
| 24H 区间极值反转 *(上下 25% 过滤)* | — | — | — | — | `91` | `-0.0537R` | `39.56%` | `0.916` | `-0.0316R` |

*\*`Qwen3-4B（思考模式）` 在 1,536 Token 预算内全部发散耗尽未能输出 `<decision_json>`，而 `MobiusDM-v2` 两款 4B 模型均可在约 1,180 Token 内 100.0% 稳定完成全部 21 键结构化裁决。*

- **如何在 `v2-Lite-4B` 与 `v2-Pro-4B` 之间选型**：
  - **`MobiusDM-v2-Lite-4B`**：擅长**全市场连续概率校准排序**（全样本 10 维平均 ROC-AUC `0.5756`、Brier `0.2351`、4 路反捷径 `100%` 显式拒绝），无需任何 BTC 大盘输入。
  - **`MobiusDM-v2-Pro-4B`**：擅长**结合 BTC 宏观语境做高精选风控过滤**——主动拦掉 `174/200`（`87.0%`）负期望噪音行情（`-0.0593R`, `PF 0.908`），仅精选放行 `26` 笔高信度信号并取得 **`+0.2208R`（`50.0%` 胜率、`PF 1.417`、`+0.2801R` 过滤区分度）**，4 路反捷径测试 `0 / 64` 绕过（在包含 174 条聚集于中性区间的 `NO_TRADE` 样本的全盘 200 条统计上，其 10 维平均 AUC 为 `0.4903`，`N=200` 抽样标准误约 `±0.041`；完整多空拆分与压力测试数据见 [`benchmarks/benchmark_results_2026.json`](benchmarks/benchmark_results_2026.json)）。

```bash
# 复现 v2-Lite-4B 与 Qwen3-4B 基线
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B \
  --baseline-llm Qwen/Qwen3-4B

# 复现 v2-Pro-4B（目标币种 + BTC 双流，--resume 自动追加至结果 JSON）
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Pro-4B \
  --batch-size 4 --resume
```

---

## 快速开始

### 方式一：本地启动全 Web 工作台

```bash
git clone https://github.com/MobiusQuant/MobiusDM-Console.git
cd MobiusDM-Console
pip install -e ".[gpu]"
# 如在 6–8 GB 显存显卡上使用 4-bit / 8-bit 量化，可额外安装：
# pip install -e ".[gpu,quant]"

# 启动并自动加载 v2-Pro-4B（目标+BTC 双流，自动同步 BTCUSDT 行情）：
MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B python app.py

# 或加载 v2-Lite-4B（单币独立版）：
# MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
# 也可直接运行 `python app.py` 打开 http://localhost:8080，在「模型管理」页随时切换两款模型
```

### 方式二：Docker Compose 一键启动

```bash
# 可通过环境变量 MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B 指定启动版本
docker compose -f docker/docker-compose.yml up mobiusdm-console-cuda   # NVIDIA GPU
docker compose -f docker/docker-compose.yml up mobiusdm-console-rocm   # AMD ROCm GPU
```

### 三大内置 Web 界面

| 界面 | 核心体验 |
| :--- | :--- |
| **01 · 推演终端** | 交互式交易对下拉搜索、TradingView K 线图（`1H`/`15M`）自动标注 `Entry / SL / TP`、运行 `v2-Pro` 时自动显示 `+BTC` 同步标识、首屏 48H & 12H 胜率矩阵、自然语言风控裁决横幅、中英文实时逐 Token 深度思考与研报流。 |
| **02 · 多币巡检** | 自由配置交易对列表批量顺序推演，实时汇总多币裁决与挂单价位；点击任意行一键跳转终端复盘完整 K 线与思考过程。 |
| **03 · 模型管理** | 浏览器内一键下载或热切换 **`MobiusDM-v2-Lite-4B`** 与 **`MobiusDM-v2-Pro-4B`**（支持本地权重目录发现），切换 `BF16` / `8-bit` / `4-bit`，实时查看显存占用、卸载释放显存及复制 API 调用代码。 |

**English 实时无损切换界面 & 浏览器内模型管理实拍：**

<p align="center">
  <img src="docs/assets/terminal_en.png" alt="MobiusDM Console English Live View" width="49%" />
  <img src="docs/assets/models_manager.png" alt="MobiusDM Console Model Manager & API Reference" width="49%" />
</p>

### 实用集成脚本与 API（`examples/` & `/docs`）

启动 `python app.py` 后访问 `http://localhost:8080/docs` 即可调试完整 REST 与 SSE 流式接口；仓库同时提供开箱即用的实战脚本（支持 `--model MobiusQuant/MobiusDM-v2-Pro-4B` 与 `--model MobiusQuant/MobiusDM-v2-Lite-4B`，自动识别是否拉取 BTC 语境）：

- **[`examples/01_python_sdk_live_binance.py`](examples/01_python_sdk_live_binance.py)** —— 10 行 Python 免 Key 拉取 Binance / OKX 实盘 K 线并流式推演
- **[`examples/02_hourly_watchlist_bot.py`](examples/02_hourly_watchlist_bot.py)** —— 1 小时收盘自动巡检 + 飞书 / Discord / Webhook 推送机器人
- **[`examples/05_rolling_replay_eval.py`](examples/05_rolling_replay_eval.py)** —— 无未来函数历史滚动回放与 48H `1:1.5` 收益统计

---

## 下一步规划

- **`v2-Lite-4B`（已发布）**：单币纯裸 K 线深度推演（`65` 软 Token），强全盘概率校准排序。
- **`v2-Pro-4B`（`v1.1.0` 新增发布）**：目标币种 + BTC 双流大盘感知深度推演（`97` 软 Token），高精选风控过滤与工作台自动 BTC 语境同步。
- **下一阶段（正在构建 · 指标专家模式）**：我们正在推进**指标专家模式**的研发——在当前纯裸 K 线感知底座之上，引入专业量化指标专家模块进行多维协同研判，进一步拓展复杂行情适应力与多策略视角。

---

## 免责声明与开源协议

- **仅供研究与学习使用**：本项目及配套模型（`MobiusDM-v2-Lite-4B`、`MobiusDM-v2-Pro-4B`）输出仅用于量化研究与技术交流，历史盲测结果不代表未来收益保证，不构成任何投资建议。
- **开源协议**：基于 [Apache License 2.0](LICENSE) 开源发布。
