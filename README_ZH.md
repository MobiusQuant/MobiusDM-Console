# MobiusDM Console

<p align="center">
  <strong>面向 <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><code>MobiusDM-v2-Lite-4B</code></a> 的开源全 Web 裸 K 线深度思考量化工作台</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="官网" /></a>
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B"><img src="https://img.shields.io/badge/Hugging%20Face-MobiusDM--v2--Lite--4B-161b22?style=flat-square&logo=huggingface&logoColor=ffd21e" alt="Hugging Face" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-%E5%8A%A0%E5%85%A5%E7%A4%BE%E7%BE%A4-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-%E5%8A%A0%E5%85%A5%E4%BA%A4%E6%B5%81%E7%BE%A4-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <a href="README.md">English</a>
  &nbsp;·&nbsp;
  <strong>简体中文</strong>
  &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a>
  &nbsp;·&nbsp;
  <a href="#2026-严格盲测对比mobiusdm-bench-2026">2026 盲测对比</a>
  &nbsp;·&nbsp;
  <a href="#下一步规划">下一步规划</a>
  &nbsp;·&nbsp;
  <a href="#加入交流社群">加入社群</a>
</p>

> **关于 [MobiusQuant](https://www.mobiusquant.ai)**（`www.mobiusquant.ai`）—— MobiusQuant 专注于**行情数据接口、量化指标研究与专属交易大模型**等方向的前沿探索与工程落地。我们长期致力于开源共建，将持续迭代并更新我们的开源交易大模型、可复现评测基准与配套研究工具。

### 加入交流社群

欢迎加入 **MobiusQuant** 官方开源社区，与量化研究者及开发者交流本地部署、分享回测与实盘观察，并第一时间体验即将推出的**指标专家模式**：

| 官方渠道 | 直达入口 | 交流内容 |
| :--- | :--- | :--- |
| **Discord** | [加入 MobiusQuant Discord 社区](https://discord.com/invite/eYR75gBq6Z) | 本地部署答疑、量化研究探讨、策略反馈与版本共创 |
| **Telegram** | [加入 MobiusQuant Telegram 群组](https://t.me/+QsEYULjEJB8wZmVk) | 实时交流互动、模型更新推送与社区动态 |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | 官方发布公告、研究进展与「指标专家模式」抢先剧透 |
| **官方网站** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | 行情数据接口、量化指标研究与 MobiusQuant 生态总览 |

---

**`MobiusDM Console`** 是由 **MobiusQuant** 开源的全 Web 交互式量化推演工作台，专为 [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B) 打造。只需一条命令启动浏览器，免 API Key 接入实时裸 K 线行情，**约 30 秒即可完成一次完整的端到端深度推演并自动标注风控挂单价位**：

1. **交互式 K 线看盘 + 自动挂单画线** —— 内置 TradingView 级 `1H` / `15M` 裸 K 线图与热门交易对下拉搜索，推演完成后自动在图表上标注入场参考位、止损线与止盈线。
2. **逐字实时流式思考与研判** —— 第 1 秒起即可观看模型展开深度思考与定量研判，支持一键切换**中文 / English** 实时展示。
3. **直观风控裁决 + 双周期胜率矩阵** —— 首屏呈现高对比度自然语言交易建议（观望空仓 / 轻仓试探 / 标准开仓 / 高信度加仓）与 48H / 12H 校准胜率分布。

<p align="center">
  <img src="docs/assets/terminal_zh.png" alt="MobiusDM Console 中文深度推演终端实拍" width="100%" />
</p>

---

## 核心功能与亮点

- **约 30 秒出完整结果，实时逐 Token 流式可见**：消费级单卡原生 BF16 **约 30–34 秒**即可完成全部深度思考、研报与 21 维交易计划（接入 vLLM 可压缩至 **12–15 秒**，批量扫描均摊 **<4 秒/币**）。
- **100% 全 Web 交互，零命令行心智负担**：打开浏览器即可一站式完成 Hugging Face 模型下载与加载、BF16 / 8-bit / 4-bit 量化切换、显存监控与释放、单币深度推演及多币种批量巡检。
- **纯裸 K 线端到端分析（单币即用）**：自动拉取 Binance / OKX 公开 `1H + 15M` 原始裸 K 线，零外部指标前置计算、无需额外大盘数据，主动以 `NO_TRADE` 拦截低期望震荡行情。
- **内置标准 API 与 Python SDK**：同步提供 `/v1/analyze`、`/v1/analyze/stream`（SSE 流式）及多币巡检接口，并附带实盘推送机器人与历史滚动回放示例脚本，方便二次开发。

---

## 为什么选择 Qwen3-4B（而非 8B 或更大尺寸模型）？

我们非常重视开源模型在个人研究者与交易员本地设备上的实际可用性。如果选用 `8B` 甚至更大参数量基座，高昂的显存门槛会把大量消费级显卡用户拒之门外。因此我们刻意采用 **`Qwen3-4B`** 轻量级小模型作为底座，并在效果上做到**完全不妥协**：

- **普通显卡即可本地流畅运行**：原生 BF16 仅需 `~8.4 GB` 显存，8-bit 仅 `~5.2 GB`，4-bit 量化低至 **`~3.5 GB` 显存**（RTX 3060 / 4060 / 4070 或 Apple Silicon Mac 均可轻松运行）。
- **准确率与分析效果毫无缩水**：在 2026 严格未见盲测中实现 **`100.0%` 逻辑与概率自洽**、**`0.5756` ROC-AUC** 与 **`+0.0624R`（`PF 1.105`）** 放行净收益，大幅领先同尺寸通用大模型与传统量化规则。

| 精度模式 (`quant`) | 峰值显存 | 推荐硬件 | 单次完整推演耗时 |
| :--- | :---: | :--- | :---: |
| **`bf16`**（原生推荐） | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **约 30–34 秒**（原生）/ **12–15 秒**（vLLM） |
| **`8bit`** | `~5.2 GB` | 8 GB 显卡（RTX 3060 / 4060 / 4070 笔记本） | 约 40–50 秒 |
| **`4bit`** (NF4) | `~3.5 GB` | 6–8 GB 消费级显卡 | 约 38–48 秒 |
| **Apple Silicon / CPU** | `16 GB+` 内存 | M1/M2/M3/M4 Mac 或多核 CPU | 原生支持 |

---

## 2026 严格盲测对比（`MobiusDM-Bench-2026`）

本仓库内置公开可一键复现的盲测基准集 **`MobiusDM-Bench-2026`**（[`benchmarks/mobiusdm_bench_2026.npz`](benchmarks/mobiusdm_bench_2026.npz)，`1.17 MB`，覆盖 **80 个交易对的 `N = 200` 条严格未见 `2026-01-04 .. 2026-10-26` 实盘切片**）与评测脚本 [`benchmarks/run_benchmark.py`](benchmarks/run_benchmark.py)。

以下全部模型与经典策略均在**完全相同的 200 条未见 2026 K 线切片**、统一 `1.5 ATR` 止损 / `1:1.5` 主止盈与扣费规则下真机实测：

| 模型 / 策略（`N = 200` 严格盲测，80 币种） | 21 键 JSON | 概率单调率 | 逻辑自洽率 | 10 维平均 AUC | Brier 校准 ↓ | 有效开仓 (`n`) | 放行净期望 R | 盈亏比 PF |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MobiusDM-v2-Lite-4B`（本模型）** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.5756`** | **`0.2351`** | `39` (`19.5%`) | **`+0.0624R`** | **`1.105`** |
| `MobiusDM-v2-Lite-4B` *(关闭风控全开仓消融)* | `100.0%` | `100.0%` | `100.0%` | `0.5756` | `0.2351` | `200` (`100%`) | `+0.0028R` | `1.004` |
| `Qwen/Qwen3-4B` *(同尺寸通用直接模式)* | `77.5%` | `32.0%` | `14.0%` | `0.4685` | `0.2862` | `155` | `-0.1764R` | `0.744` |
| `Qwen/Qwen3-4B` *(同尺寸思考模式 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | — | `0` | — | — |
| 无过滤全做多 *(1:1.5)* | — | — | — | — | — | `200` | `-0.0741R` | `0.885` |
| 无过滤全做空 *(1:1.5)* | — | — | — | — | — | `200` | `+0.0028R` | `1.004` |
| 24H 动量跟随 | — | — | — | — | — | `200` | `-0.1151R` | `0.828` |
| 24H 区间均值回归 | — | — | — | — | — | `200` | `-0.0086R` | `0.986` |
| 24H 区间极值反转 *(上下 25% 过滤)* | — | — | — | — | — | `91` | `-0.0537R` | `0.916` |

*\*`Qwen3-4B（思考模式）` 在 1,536 Token 预算内全部发散耗尽未能输出 `<decision_json>`，而 `MobiusDM-v2-Lite-4B` 仅需约 1,176 Token 即可 100.0% 稳定完成全部推演与裁决。*

- **全面领先同尺寸通用 4B 大模型**：在相同盘面数据与规则下，零样本 `Qwen/Qwen3-4B` 有 68% 违反概率单调性、86% 自相矛盾、AUC 仅 `0.4685` 并大亏 `-0.1764R`（`PF 0.744`）；`MobiusDM-v2-Lite-4B` 在 AUC 上领先 **`+10.71` 个百分点**，保持 `100.0%` 逻辑与概率自洽。
- **`NO_TRADE` 主动风控成效显著（`+0.0741R` 区分度）**：模型主动过滤掉 `161/200`（`80.5%`）噪音震荡切片（被拦截组平均 `-0.0117R / PF 0.981`），精选放行的 39 笔交易实现 **`+0.0624R`（`43.59%` 胜率、`PF 1.105`）**，跑赢所有传统量化规则与无风控版本。

```bash
# 本地一键复现全部评测数据
python benchmarks/run_benchmark.py \
  --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B \
  --baseline-llm Qwen/Qwen3-4B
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

# 启动后打开 http://localhost:8080，在「模型管理」页一键加载权重即可使用
MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
```

### 方式二：Docker Compose 一键启动

```bash
docker compose -f docker/docker-compose.yml up mobiusdm-console-cuda   # NVIDIA GPU
docker compose -f docker/docker-compose.yml up mobiusdm-console-rocm   # AMD ROCm GPU
```

### 三大内置 Web 界面

| 界面 | 核心体验 |
| :--- | :--- |
| **01 · 推演终端** | 交互式交易对下拉搜索、TradingView K 线图（`1H`/`15M`）自动标注 `Entry / SL / TP`、首屏 48H & 12H 胜率矩阵、自然语言风控裁决横幅、中英文实时逐 Token 深度思考与研报流。 |
| **02 · 多币巡检** | 自由配置交易对列表批量顺序推演，实时汇总多币裁决与挂单价位；点击任意行一键跳转终端复盘完整 K 线与思考过程。 |
| **03 · 模型管理** | 浏览器内一键下载或加载本地权重，切换 `BF16` / `8-bit` / `4-bit`，实时查看显存占用、卸载释放显存及复制 API 调用代码。 |

**English 实时无损切换界面 & 浏览器内模型管理实拍：**

<p align="center">
  <img src="docs/assets/terminal_en.png" alt="MobiusDM Console English Live View" width="49%" />
  <img src="docs/assets/models_manager.png" alt="MobiusDM Console Model Manager & API Reference" width="49%" />
</p>

### 实用集成脚本与 API（`examples/` & `/docs`）

启动 `python app.py` 后访问 `http://localhost:8080/docs` 即可调试完整 REST 与 SSE 流式接口；仓库同时提供开箱即用的实战脚本：

- **[`examples/01_python_sdk_live_binance.py`](examples/01_python_sdk_live_binance.py)** —— 10 行 Python 免 Key 拉取 Binance / OKX 实盘 K 线并流式推演
- **[`examples/02_hourly_watchlist_bot.py`](examples/02_hourly_watchlist_bot.py)** —— 1 小时收盘自动巡检 + 飞书 / Discord / Webhook 推送机器人
- **[`examples/05_rolling_replay_eval.py`](examples/05_rolling_replay_eval.py)** —— 无未来函数历史滚动回放与 48H `1:1.5` 收益统计

---

## 下一步规划

- **当前版本（`v2-Lite` · 纯裸 K 线模式）**：聚焦零外部指标的纯裸 K 线端到端深度推演，30 秒级本地响应，配套全 Web 工作台 `MobiusDM-Console`。
- **下一阶段（正在构建 · 指标专家模式）**：我们正在推进**指标专家模式**的研发——在当前纯裸 K 线感知底座之上，引入专业量化指标专家模块进行多维协同研判，进一步拓展复杂行情适应力与多策略视角。

---

## 免责声明与开源协议

- **仅供研究与学习使用**：本项目及配套模型输出仅用于量化研究与技术交流，历史盲测结果不代表未来收益保证，不构成任何投资建议。
- **开源协议**：基于 [Apache License 2.0](LICENSE) 开源发布。
