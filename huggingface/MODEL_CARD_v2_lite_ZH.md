# MobiusDM-v2-Lite-4B

<p align="center">
  <strong>端到端原生裸 K 线深度思考量化研究模型（单币种 <code>v2-Lite</code>）</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="官网" /></a>
  <a href="https://github.com/MobiusQuant/mobiusdm-console"><img src="https://img.shields.io/badge/GitHub-mobiusdm--console-161b22?style=flat-square&logo=github&logoColor=ffffff" alt="GitHub" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-%E5%8A%A0%E5%85%A5%E7%A4%BE%E7%BE%A4-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-%E5%8A%A0%E5%85%A5%E4%BA%A4%E6%B5%81%E7%BE%A4-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B">English</a>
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

---

## MobiusDM v2 开源模型家族

| 模型版本 | 输入模态 | 软 Token 规模 | 适用场景 | 2026 严格盲测核心表现（`N = 200`，80 币种） |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B/blob/main/README_ZH.md)** *（本模型）* | 单币独立 `1H + 15M` 裸 K 线 | `65`（`0.99 MB`） | 零大盘依赖、单币全市场连续概率排序与校准 | **`0.5756` 平均 AUC · `0.2351` Brier** · `39` 笔放行（`+0.0624R`, `PF 1.105`） |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B/blob/main/README_ZH.md)** *（新增）* | **目标币 + BTC 大盘**双流 `1H + 15M` 裸 K 线 | `97`（`2.42 MB`） | 高选择性噪音过滤、山寨币与 BTC 宏观大盘共振分析 | **`26` 笔精选放行（`13.0%`）· `+0.2208R` · 胜率 `50.0%` · `PF 1.417` · 过滤差 `+0.2801R`** |

两款模型均已在 [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console)（`v1.1.0+`）Web 工作台中支持一键切换。

### 加入交流社群

欢迎加入 **MobiusQuant** 官方开源社区，交流本地部署、分享回测与实盘观察，并第一时间体验即将推出的**指标专家模式**：

| 官方渠道 | 直达入口 | 交流内容 |
| :--- | :--- | :--- |
| **Discord** | [加入 MobiusQuant Discord 社区](https://discord.com/invite/eYR75gBq6Z) | 本地部署答疑、量化研究探讨、策略反馈与版本共创 |
| **Telegram** | [加入 MobiusQuant Telegram 群组](https://t.me/+QsEYULjEJB8wZmVk) | 实时交流互动、模型更新推送与社区动态 |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | 官方发布公告、研究进展与「指标专家模式」抢先剧透 |
| **官方网站** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | 行情数据接口、量化指标研究与 MobiusQuant 生态总览 |

---

**`MobiusDM-v2-Lite-4B`** 是由 **MobiusQuant** 开源的 4B 多模态量化深度思考模型。模型直接读取原始多周期裸 K 线（`1H` + `15M` OHLCV），不依赖任何外部技术指标和大盘上下文，**约 30 秒即可完成一次完整的定量推演并输出结果**：

1. **透明深度思考（`<mobius_think>`）** —— 逐步梳理盘面结构、量价特征、波动成本、双周期概率与扣费净期望，拒绝黑盒拍脑袋。
2. **精炼定量研报（`<mobiusdm_report>`）** —— 总结行情状态、48H / 12H 校准胜率、标准止盈止损挂单几何与执行纪律。
3. **结构化交易计划（`<decision_json>`）** —— 输出 100% 自洽的 21 维 JSON 结果，包含四档裁决（`NO_TRADE` / `LIGHT` / `PASS` / `STRONG`）、方向、建议仓位、止损止盈价位及双周期胜率矩阵。

---

## 核心功能与亮点

- **约 30 秒出完整结果，支持实时逐字流式推演**：消费级单卡原生 BF16 约 **30–34 秒**即可完整输出思考、研报与 21 维裁决（接入 vLLM 等加速引擎可压缩至 **12–15 秒**，批量扫描均摊 **<4 秒/币**），且第 1 秒起即可逐 Token 实时观看推演过程。
- **纯裸 K 线端到端理解（单币即用）**：只需输入单一交易对的原始 `1H` + `15M` 裸 K 线，零外部指标前置计算、无需额外大盘数据，天然适配任意币价量级。
- **双周期校准胜率 + 主动风控过滤**：同步输出 **48H**（`1:1`、`1:1.5`、`1:2`）与 **12H**（`1:1`、`1:1.5`）单调胜率分布，扣减双边费滑后主动以 `NO_TRADE` 拦截低胜率震荡噪音，避免频繁无效交易。
- **开箱即用的全 Web 交互工作台**：搭配开源项目 [`mobiusdm-console`](https://github.com/MobiusQuant/mobiusdm-console)，在浏览器中即可获得交互式 K 线图（自动标注入场/止损/止盈线）、中英文实时流式推演、多币种批量巡检与 REST/SSE 接口。

---

## 为什么选择 Qwen3-4B（而非 8B 或更大尺寸模型）？

我们非常重视开源模型在个人研究者和交易员本地设备上的可用性。如果盲目采用 `8B` 甚至更大参数量的基座，会直接带来高昂的显存门槛，将大量普通消费级显卡用户拒之门外。因此我们刻意选择了 **`Qwen3-4B`** 这种轻量级小模型作为底座，并在效果上做到**完全不妥协**：

- **极低硬件门槛**：原生 BF16 仅需 `~8.4 GB` 显存，8-bit 仅 `~5.2 GB`，4-bit 量化更是低至 **`~3.5 GB` 显存**——普通 6–12 GB 消费级显卡（RTX 3060 / 4060 / 4070）或 Apple Silicon Mac 都能轻松本地跑起来。
- **准确率与分析效果毫无缩水**：通过针对裸 K 线的端到端专项训练，这个 4B 小模型在严格未见的 2026 实盘盲测中实现了 **`100.0%` 格式/单调/逻辑自洽**、**`0.5756` ROC-AUC**、**`0.2351` Brier 校准** 以及 **`+0.0624R`（`PF 1.105`）** 的放行净收益，大幅超越同尺寸通用大模型与各类传统量化规则。

| 精度 / 量化模式 | 显存占用 | 推荐硬件 | 单次完整推演耗时 |
| :--- | :---: | :--- | :---: |
| **BF16（原生推荐）** | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **约 30–34 秒**（原生 PyTorch）/ **12–15 秒**（vLLM） |
| **8-bit (`bitsandbytes`)** | `~5.2 GB` | 8 GB 显卡（RTX 3060 / 4060 / 4070 笔记本） | 约 40–50 秒 |
| **4-bit NF4 (`bitsandbytes`)** | `~3.5 GB` | 6–8 GB 消费级显卡 | 约 38–48 秒 |
| **Apple Silicon (MPS) / CPU** | `16 GB+` 内存 | M1/M2/M3/M4 Mac 或多核 CPU | 原生支持 |

---

## 2026 严格盲测对比（`MobiusDM-Bench-2026`）

我们同步开源了可一键复现的公开盲测基准集 **`MobiusDM-Bench-2026`**（[`benchmarks/mobiusdm_bench_2026.npz`](https://github.com/MobiusQuant/mobiusdm-console/tree/main/benchmarks)，`1.17 MB`，包含覆盖 **80 个交易对的 `N = 200` 条严格未见 `2026-01-04 .. 2026-10-26` 实盘切片**）与评测脚本 [`benchmarks/run_benchmark.py`](https://github.com/MobiusQuant/mobiusdm-console/blob/main/benchmarks/run_benchmark.py)。

以下全部模型与传统策略均在**完全相同的 200 条未见 2026 K 线切片**、统一 `1.5 ATR` 止损 / `1:1.5` 主止盈与扣费规则下真机实测：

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

- **全面领先同尺寸通用 4B 大模型**：喂入相同盘面数据与规则，零样本 `Qwen/Qwen3-4B` 有 68% 违反概率单调性、86% 自相矛盾、AUC 仅 `0.4685` 且盲目开仓亏损 `-0.1764R`（`PF 0.744`）；`MobiusDM-v2-Lite-4B` 在 AUC 上领先 **`+10.71` 个百分点**，且保持 `100.0%` 逻辑与概率自洽。
- **`NO_TRADE` 主动风控过滤成效显著（`+0.0741R` 区分度）**：模型主动过滤掉 `161/200`（`80.5%`）噪音切片（被拦截组平均 `-0.0117R / PF 0.981`），精选放行的 39 笔交易获得 **`+0.0624R`**（`1:1.5` 胜率 `43.59%`，**`PF 1.105`**），跑赢所有传统量化规则与无风控全开仓版本。

```bash
# 本地一键复现全部评测数据
git clone https://github.com/MobiusQuant/mobiusdm-console.git && cd mobiusdm-console
python benchmarks/run_benchmark.py --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Lite-4B --baseline-llm Qwen/Qwen3-4B
```

---

## 快速开始

> [!NOTE]
> 由于 `MobiusDM-v2-Lite-4B` 需要直接读取原始 K 线张量，请通过官方 [`mobiusdm-console`](https://github.com/MobiusQuant/mobiusdm-console) Web 工作台或 Python SDK 调用，不要使用纯文本 `transformers.pipeline`。

### 方式一：启动全 Web 工作台（`mobiusdm-console`）

```bash
git clone https://github.com/MobiusQuant/mobiusdm-console.git
cd mobiusdm-console
pip install -e ".[gpu]"

MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Lite-4B python app.py
# 浏览器打开 http://localhost:8080 即可使用
```

### 方式二：Python SDK 调用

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

print(result["decision"])   # 21 字段结构化裁决与 48H/12H 胜率矩阵
```

---

## 输出规范与示例

### 四档裁决说明（扣费净期望 `expected_net_r`）

| `action` | `expected_net_r` 区间 | `size_multiplier` | `side` | 执行建议 |
| :--- | :---: | :---: | :---: | :--- |
| `NO_TRADE` | `≤ +0.01R` | `0.0x` | `flat` | 观望空仓（扣费后缺乏正期望优势） |
| `LIGHT` | `+0.01R ~ +0.05R` | `0.5x` | `long` / `short` | 轻仓试探，同步挂硬止损止盈 |
| `PASS` | `+0.05R ~ +0.10R` | `1.0x` | `long` / `short` | 标准开仓，同步挂标准止损止盈 |
| `STRONG` | `≥ +0.10R` | `1.5x` | `long` / `short` | 高信度加仓，严格执行止损纪律 |

### 完整中文输出示例

```text
<mobius_think>
步骤1[裸K线盘面定位与量价结构]: 24h分位=67.5%（24h区间中轴震荡带），6h/24h分化震荡，量比=1.49（短线明显放量活跃）。
步骤2[大盘语境与波动成本评估]: 单币模式，24h波幅=1.30%，1.5ATR止损=1.95%、费滑=0.053R。
步骤3[多周期漂移与48h三档单调胜率推演]: 6h漂移=-0.160ATR，48h1:1.5多/空=35.31%/41.00%（三档单调通过），隐含EV多/空=-0.1601R/+0.0016R。
步骤4[12h短周期单调胜率与双周期共振检验]: 12h1:1.5多/空=30.71%/38.71%，偏优=做空(SHORT)，12h与48h同向共振。
步骤5[1:1.5主基准期望收益与四档裁决门槛核对]: 优侧=做空(SHORT)、净期望=+0.0016R，<=0.01R触发NO_TRADE(0.0x)。
步骤6[双情景压力测试与一致性终核]: 止盈3078.50/止损3242.00纪律锁定，核验裁决=NO_TRADE、方向=空仓观望(FLAT)、仓位=0.0x一致。
</mobius_think>

<mobiusdm_report>
裸K线多周期盘面与波动率: ETHUSDT最新1h收盘=3180.00，24h涨跌=+1.34%、6h涨跌=-0.70%（24h区间分位=67.5%），24h均波幅=1.30%，6h/72h量比=1.49，末棒实体=+15.4%、近1h(15m)涨跌=+0.18%；预期6h收益=-0.160ATR、预期24h波动对数比=+0.200（预期未来24h波动率明显扩张）。

48h与12h双周期单调概率推演: 48h多/空单调胜率推演为1:1=45.19%/51.27%、1:1.5=35.31%/41.00%、1:2=28.11%/34.21%；12h短周期多/空单调胜率为1:1=43.03%/48.80%、1:1.5=30.71%/38.71%；扣减费滑损耗=0.053R后，候选优侧=做空(SHORT)、主基准档位=1:1.5，校准胜率=41.00%、预期净收益=+0.0016R。

标准挂单几何与盈亏测算: 参考入场=3180.00、标准1.5ATR止损=3242.00(1.95%)、1:1.5止盈=3078.50(3.19%)，双边费滑损耗=0.053R。

核心风险与执行纪律: 预期净收益=+0.0016R缺乏足够正期望优势，裁决为NO_TRADE(观望不开仓)，执行方向=空仓观望(FLAT)，仓位系数=0.0x，严格空仓观望等待更优结构。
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

## 下一步规划

- **当前版本（`v2-Lite` · 纯裸 K 线模式）**：聚焦零外部指标的纯裸 K 线端到端深度推演，30 秒级本地响应，配套全 Web 工作台 `mobiusdm-console`。
- **下一阶段（正在构建 · 指标专家模式）**：我们正在推进**指标专家模式**的研发——在当前纯裸 K 线感知底座之上，引入专业量化指标专家模块进行多维协同研判，进一步拓展复杂行情适应力与多策略视角。

---

## 免责声明与开源协议

- **仅供研究与学习使用**：本模型及全部输出仅用于量化研究与技术交流，历史盲测结果不代表未来收益保证，不构成任何投资建议。
- **开源协议**：基于 [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) 开源，基座权重源自 `Qwen/Qwen3-4B-Base`。

```bibtex
@misc{mobiusdm2026v2lite,
  title  = {MobiusDM-v2-Lite-4B: End-to-End Raw K-Line Deep-Think Quantitative Research Model},
  author = {MobiusQuant},
  year   = {2026},
  url    = {https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B}
}
```
