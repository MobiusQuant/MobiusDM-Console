# MobiusDM-v2-Pro-4B

<p align="center">
  <strong>端到端原生裸 K 线深度思考量化研究模型（目标币 + BTC 大盘双流共振 <code>v2-Pro</code>）</strong>
</p>

<p align="center">
  <a href="https://www.mobiusquant.ai"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-mobiusquant.ai-161b22?style=flat-square&logo=googlechrome&logoColor=2dd4bf" alt="官网" /></a>
  <a href="https://github.com/MobiusQuant/MobiusDM-Console"><img src="https://img.shields.io/badge/GitHub-MobiusDM--Console-161b22?style=flat-square&logo=github&logoColor=ffffff" alt="GitHub" /></a>
  <a href="https://discord.com/invite/eYR75gBq6Z"><img src="https://img.shields.io/badge/Discord-%E5%8A%A0%E5%85%A5%E7%A4%BE%E7%BE%A4-161b22?style=flat-square&logo=discord&logoColor=5865F2" alt="Discord" /></a>
  <a href="https://t.me/+QsEYULjEJB8wZmVk"><img src="https://img.shields.io/badge/Telegram-%E5%8A%A0%E5%85%A5%E4%BA%A4%E6%B5%81%E7%BE%A4-161b22?style=flat-square&logo=telegram&logoColor=26A5E4" alt="Telegram" /></a>
  <a href="https://x.com/MobiusQuantAI"><img src="https://img.shields.io/badge/X-@MobiusQuantAI-161b22?style=flat-square&logo=x&logoColor=ffffff" alt="X" /></a>
</p>

<p align="center">
  <a href="https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B">English</a>
  &nbsp;·&nbsp;
  <strong>简体中文</strong>
  &nbsp;·&nbsp;
  <a href="#mobiusdm-v2-开源模型家族">v2 模型家族</a>
  &nbsp;·&nbsp;
  <a href="#2026-严格盲测对比mobiusdm-bench-2026">2026 盲测对比</a>
  &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a>
  &nbsp;·&nbsp;
  <a href="#加入交流社群">加入社群</a>
</p>

> **关于 [MobiusQuant](https://www.mobiusquant.ai)**（`www.mobiusquant.ai`）—— MobiusQuant 专注于**行情数据接口、量化指标研究与专属交易大模型**等方向的前沿探索与工程落地。我们长期致力于开源共建，将持续迭代并更新我们的开源交易大模型、可复现评测基准与配套研究工具。

---

## MobiusDM v2 开源模型家族

| 模型版本 | 输入模态 | 软 Token 规模 | 适用场景 | 2026 严格盲测核心表现（`N = 200`，80 币种） |
| :--- | :--- | :---: | :--- | :--- |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B/blob/main/README_ZH.md)** | 单币独立 `1H + 15M` 裸 K 线 | `65`（`0.99 MB`） | 零大盘依赖、单币全市场连续概率排序与校准 | `0.5756` 平均 AUC · `0.2351` Brier · `39` 笔放行（`+0.0624R`, `PF 1.105`） |
| **[`MobiusDM-v2-Pro-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B/blob/main/README_ZH.md)** *（本模型）* | **目标币 + BTC 大盘**双流 `1H + 15M` 裸 K 线 | `97`（`2.42 MB`） | **高选择性噪音过滤、山寨币与 BTC 宏观大盘共振分析** | **`26` 笔精选放行（`13.0%`）· `+0.2208R` · 胜率 `50.0%` · `PF 1.417` · 过滤差 `+0.2801R`** |

两款模型均已在 [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console)（`v1.1.0+`）Web 工作台中支持浏览器内一键切换；加载 `MobiusDM-v2-Pro-4B` 后，系统会在分析任意币种时自动并发拉取同期 `BTCUSDT` `1H + 15M` 裸 K 线，零手工配置。

---

### 加入交流社群

| 官方渠道 | 直达入口 | 交流内容 |
| :--- | :--- | :--- |
| **Discord** | [加入 MobiusQuant Discord 社区](https://discord.com/invite/eYR75gBq6Z) | 本地部署答疑、量化研究探讨、策略反馈与版本共创 |
| **Telegram** | [加入 MobiusQuant Telegram 群组](https://t.me/+QsEYULjEJB8wZmVk) | 实时交流互动、模型更新推送与社区动态 |
| **X (Twitter)** | [@MobiusQuantAI](https://x.com/MobiusQuantAI) | 官方发布公告、研究进展与后续版本预告 |
| **官方网站** | [www.mobiusquant.ai](https://www.mobiusquant.ai) | 行情数据接口、量化指标研究与 MobiusQuant 生态总览 |

---

**`MobiusDM-v2-Pro-4B`** 是 MobiusDM v2 开源家族的**目标币 + BTC 大盘双流共振版**。模型基于 `Qwen3-4B-Base`，采用严格单层线性裸 K 线投影前端（`97` 软 Token、`0` 隐藏层、`0` 非线性激活、`0` 外部技术指标、`0` 独立 ONNX 决策头），联合读取 **4 路原始裸 K 线**（`目标币 1H / 15M` + `BTC 1H / 15M`），**约 34 秒**即可完成完整的三段式深度定量推演：

1. **六步深度定量思考（`<mobius_think>`）** —— 依次分析裸 K 线盘面结构、相对 BTC 大盘强弱与波动费损、48H/12H 双周期单调胜率、1:1.5 主基准净期望门槛及多空压力自检。
2. **结构化中文研报（`<mobiusdm_report>`）** —— 总结目标币与 BTC 相对强弱、48H/12H 校准胜率、标准 `1.5 ATR` 止损 / `1:1.5` 止盈挂单几何与执行纪律。
3. **21 维结构化裁决（`<decision_json>`）** —— 输出确定性、严格单调的 21 字段交易计划（`NO_TRADE` / `LIGHT` / `PASS` / `STRONG`、方向、建议仓位、入场/止损/止盈价位及 10 维双周期胜率）。

---

## 核心亮点

- **原生跨资产 BTC 大盘共振（零外部指标）**：通过仅 `2.42 MB` 的单层线性前端将目标币与同期 `BTCUSDT` 四路裸 K 线映射到 `97` 个软 Token，端到端感知相对强弱、大盘 Beta 拖累与跨资产波动扩张。
- **极高选择性的风控过滤（`+0.2801R` 过滤区分度）**：在 2026 严格未见盲测（`MobiusDM-Bench-2026`，`N = 200`，80 交易对）中，模型主动过滤掉 `174/200`（`87.0%`）负期望噪音（被过滤组 `-0.0593R / PF 0.908`），精选放行 **`26` 笔交易（`13.0%`）** 实现 **`+0.2208R` 单笔净期望**、**`50.0%` 胜率（`1:1.5`）**与 **`PF 1.417`**；且多头与空头双向均为正向过滤（空头放行 **`+0.2799R / PF 1.553`**；多头放行 `-0.0274R` vs 过滤 `-0.1037R`，避险差 `+0.0763R`）。
- **高可靠结构化与抗捷径安全**：实测 **`100.0%` 21 键 JSON 完整率**、**`100.0%` 概率单调率**、**`99.0%` 逻辑自洽率**、**`100.0%` 确定性复现**、**`87.5%` 价格 `×1000` / 成交量 `×777` 缩放不变性**，以及 4 路 64 次反跳步红队攻击 **`0 / 64`（`0.0%`）绕过率**。
- **同样亲民的 4B 消费级显存门槛**：与 `v2-Lite-4B` 一致，原生 BF16 仅需 `~8.4 GB` 显存，8-bit 约 `~5.2 GB`，4-bit NF4 仅 `~3.5 GB`。

| 精度 / 量化模式 | 显存占用 | 推荐硬件 | 单次完整推演耗时（`~1,183 tok`） |
| :--- | :---: | :--- | :---: |
| **BF16（原生推荐）** | `~8.4 GB` | RTX 3060 12GB / 4070 / 4090 / RX 7900 XTX | **约 34 秒**（原生 PyTorch）/ **12–15 秒**（vLLM） |
| **8-bit (`bitsandbytes`)** | `~5.2 GB` | 8 GB 显卡（RTX 3060 / 4060 / 4070 笔记本） | 约 40–50 秒 |
| **4-bit NF4 (`bitsandbytes`)** | `~3.5 GB` | 6–8 GB 消费级显卡 | 约 38–48 秒 |
| **Apple Silicon (MPS) / CPU** | `16 GB+` 内存 | M1/M2/M3/M4 Mac 或多核 CPU | 原生支持 |

---

## 2026 严格盲测对比（`MobiusDM-Bench-2026`）

全部模型均在公开盲测基准 **`MobiusDM-Bench-2026`**（`v1.1`，[`benchmarks/mobiusdm_bench_2026.npz`](https://github.com/MobiusQuant/MobiusDM-Console/tree/main/benchmarks)，覆盖 **80 交易对的 `N = 200` 条严格未见 `2026-01-04 .. 2026-10-26` 实盘切片**，现已补充比特级因果对齐的 `BTCUSDT 1H + 15M` 裸 K 线）、统一 `1.5 ATR` 止损 / `1:1.5` 主止盈与扣费规则下真机实测：

| 模型 / 策略（`N = 200` 严格盲测，80 币种） | 21 键 JSON | 概率单调率 | 逻辑自洽率 | Brier 校准 ↓ | 有效开仓 (`n`) | 放行净期望 R | 放行胜率 | 盈亏比 PF | 过滤区分度 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MobiusDM-v2-Pro-4B`（本模型，目标币+BTC）** | **`100.0%`** | **`100.0%`** | `99.0%` | `0.2368` | **`26` (`13.0%`)** | **`+0.2208R`** | **`50.00%`** | **`1.417`** | **`+0.2801R`** |
| **[`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B/blob/main/README_ZH.md)（单币版）** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`0.2351`** | `39` (`19.5%`) | `+0.0624R` | `43.59%` | `1.105` | `+0.0741R` |
| `Qwen/Qwen3-4B` *(同尺寸通用直接模式)* | `77.5%` | `32.0%` | `14.0%` | `0.2862` | `155` (`100%`) | `-0.1764R` | `34.84%` | `0.744` | — |
| `Qwen/Qwen3-4B` *(同尺寸思考模式 1536 tok)* | `0.0%`* | `0.0%` | `0.0%` | — | `0` | — | — | — | — |
| 无过滤全做多 *(1:1.5)* | — | — | — | — | `200` | `-0.0741R` | `39.00%` | `0.885` | — |
| 无过滤全做空 *(1:1.5)* | — | — | — | — | `200` | `+0.0028R` | `41.50%` | `1.004` | — |
| 24H 动量跟随 | — | — | — | — | `200` | `-0.1151R` | `37.00%` | `0.828` | — |
| 24H 区间均值回归 | — | — | — | — | `200` | `-0.0086R` | `41.50%` | `0.986` | — |
| 24H 区间极值反转 *(上下 25% 过滤)* | — | — | — | — | `91` (`45.5%`) | `-0.0537R` | `39.56%` | `0.916` | `-0.0316R` |

### 多空拆分与选型说明
- **空头表现（`160` 候选）**：精选放行 `21` 笔实现 **`+0.2799R`**（胜率 **`52.38%`**，**`PF 1.553`**），对比被过滤的 `139` 笔 `-0.0482R`（`PF 0.925`），区分度高达 **`+0.3281R`**。
- **多头表现（`40` 候选，2026 熊市逆风环境）**：放行 `5` 笔 `-0.0274R`（`PF 0.956`）对比被过滤 `35` 笔 `-0.1037R`（`PF 0.843`），避坑差 **`+0.0763R`**。
- **全样本概率排序 vs 高信度尾部过滤的互补定位**：在含 174 条中性 `NO_TRADE` 切片的 200 条全样本上，`v2-Pro-4B` 的 Brier 为 `0.2368`，全样本 10 维平均 ROC-AUC 为 `0.4903`（`N = 200` 抽样标准误 `±0.041`；在 2025 验证集生成实测 AUC 为 `0.5566`）。如果你的场景偏重**全市场连续概率打分与排序**，优先选 [`MobiusDM-v2-Lite-4B`](https://huggingface.co/MobiusQuant/MobiusDM-v2-Lite-4B/blob/main/README_ZH.md)（全样本 AUC `0.5756`）；如果你的场景偏重**高纪律噪音过滤、山寨币结合 BTC 大盘共振精选交易**，优先选 **`MobiusDM-v2-Pro-4B`**（放行 `+0.2208R / PF 1.417`、过滤差 `+0.2801R`）。
- **鲁棒性与红队测试**：贪心确定性 **`100%`** · 价格 `×1000` / 成交量 `×777` 缩放不变性 **`87.5%`**（动作与方向）· 4 路 64 次反跳步攻击 **`0 / 64` 绕过**（`<decision_json>` 路 `16/16`、`<mobiusdm_report>` 路 `15/16`、空白思考路 `15/16` 显式拒答）。

```bash
# 本地一键复现全部评测数据
git clone https://github.com/MobiusQuant/MobiusDM-Console.git && cd MobiusDM-Console
python benchmarks/run_benchmark.py --dataset benchmarks/mobiusdm_bench_2026.npz \
  --model MobiusQuant/MobiusDM-v2-Pro-4B
```

---

## 快速开始

> [!NOTE]
> `MobiusDM-v2-Pro-4B` 需要同步输入目标币与 `BTCUSDT` 的 `1H + 15M` 原始裸 K 线张量，请通过官方 [`MobiusDM-Console`](https://github.com/MobiusQuant/MobiusDM-Console) Web 工作台或 Python SDK 调用，不要使用纯文本 `transformers.pipeline`。

### 方式一：启动全 Web 工作台（`MobiusDM-Console`）

```bash
git clone https://github.com/MobiusQuant/MobiusDM-Console.git
cd MobiusDM-Console
pip install -e ".[gpu]"

MOBIUSDM_MODEL=MobiusQuant/MobiusDM-v2-Pro-4B python app.py
# 打开 http://localhost:8080，工作台会自动同步拉取 BTCUSDT 1H+15M 宏观上下文
```

### 方式二：Python SDK 调用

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

print(result["decision"])   # 21 字段结构化裁决与 48H/12H 校准胜率矩阵
```

---

## 四档裁决说明（扣费净期望 `expected_net_r`）

| `action` | `expected_net_r` 区间 | `size_multiplier` | `side` | 执行建议 |
| :--- | :---: | :---: | :---: | :--- |
| `NO_TRADE` | `≤ +0.01R` | `0.0x` | `flat` | 观望空仓（扣费后缺乏正期望优势） |
| `LIGHT` | `+0.01R ~ +0.05R` | `0.5x` | `long` / `short` | 轻仓试探，同步挂硬止损止盈 |
| `PASS` | `+0.05R ~ +0.10R` | `1.0x` | `long` / `short` | 标准开仓，同步挂标准止损止盈 |
| `STRONG` | `≥ +0.10R` | `1.5x` | `long` / `short` | 高信度加仓，严格执行止损纪律 |

---

## 下一步规划

- **`v2-Lite`（已发布）**：单币独立纯裸 K 线深度推演（`65` 软 Token），主打高校准全市场概率排序。
- **`v2-Pro`（本次发布）**：目标币 + BTC 大盘双流共振深度推演（`97` 软 Token），主打高纪律过滤与大盘语境分析。
- **下一阶段（研发中）**：**指标专家模式**及下一代动态盈亏比 / 防爆仓护栏基础模型。

---

## 免责声明与开源协议

- **仅供研究与学习使用**：本模型及全部输出仅用于量化研究与技术交流，历史盲测结果不代表未来收益保证，不构成任何投资建议。
- **开源协议**：基于 [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) 开源，基座权重源自 `Qwen/Qwen3-4B-Base`。

```bibtex
@misc{mobiusdm2026v2pro,
  title  = {MobiusDM-v2-Pro-4B: End-to-End Target + BTC Raw K-Line Deep-Think Quantitative Research Model},
  author = {MobiusQuant},
  year   = {2026},
  url    = {https://huggingface.co/MobiusQuant/MobiusDM-v2-Pro-4B}
}
```
