(() => {
  "use strict";

  const POPULAR_PAIRS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT",
    "XRPUSDT", "DOGEUSDT", "ADAUSDT", "AVAXUSDT",
    "LINKUSDT", "SUIUSDT", "DOTUSDT", "LTCUSDT",
  ];

  const I18N = {
    en: {
      refresh: "Refresh",
      navTerminal: "Terminal",
      navWatchlist: "Watchlist",
      navModels: "Models",
      rangePos: "24H RANGE POS",
      atr24: "ATR 24H",
      volRatio: "6H / 72H VOL",
      body1h: "LAST 1H BODY",
      m15Delta: "15M (1H Δ)",
      m15Range: "15M RANGE MULT",
      stageIdle: "Idle · Click above to run raw-OHLCV Deep-Think",
      stageInit: "Encoding multi-timeframe raw OHLCV...",
      stageThink: "Stage 1/3 · Deep-Think reasoning...",
      stageReport: "Stage 2/3 · Writing quantitative analysis...",
      stageDecision: "Stage 3/3 · Locking trade plan & win probabilities...",
      stageDone: "Completed",
      verdictBadgeIdle: "READY",
      verdictIdleTitle: "No Verdict Generated Yet",
      verdictIdleSub: "Analyze raw 1H / 15M OHLCV structure to compute dual-horizon win rates, net expected R, and bracket levels.",
      expectedNetR: "EXPECTED NET R",
      winProb: "1:1.5 WIN PROB",
      stopLoss: "STOP LOSS",
      takeProfit: "TAKE PROFIT",
      probTitle: "48H / 12H Dual-Horizon Win Probabilities",
      tabStream: "Reasoning & Analysis",
      tabJson: "Decision JSON",
      copy: "Copy JSON",
      copied: "Copied",
      emptyStream: "Click the button above to watch real-time token-by-token reasoning and quantitative analysis directly from raw OHLCV candles.",
      thinkStreaming: "Thinking live",
      thinkDone: "Thought process",
      lockingMsg: "Streaming structured decision parameters & filling 48H/12H probability bars...",
      symPlaceholder: "Search or type pair + Enter (e.g. PEPEUSDT)",
      colVerdict: "VERDICT",
      colDir: "BIAS",
      wlTitle: "Multi-Symbol Watchlist Scanner",
      wlSub: "Scan raw OHLCV pairs sequentially with full Deep-Think reasoning. Click Inspect on any row to view its full chart and analysis.",
      wlRun: "Start Scan",
      wlScanning: "Scanning...",
      wlIdle: "Idle · Configure symbols and click Start Scan.",
      wlEmpty: "No watchlist results yet.",
      mdTitle: "Model Manager & API Reference",
      mdSub: "Download, load, switch, or unload MobiusDM-v2-Lite-4B / MobiusDM-v2-Pro-4B weights directly in the browser — zero terminal commands required.",
      mdUnload: "Unload Model",
      mdLoadTitle: "Load Weights (Hugging Face or Local Path)",
      mdSourceLbl: "Model Repo ID or Local Folder",
      mdQuantLbl: "Precision / Quantization",
      mdDeviceLbl: "Compute Device",
      mdLoadBtn: "Download & Load Model",
      mdPresetsTitle: "Official Open-Source Release & Local Folders",
      mdApiTitle: "REST & Live SSE Integration Snippets",
      noModelMsg: "No model loaded yet — switching to Models view to load MobiusDM-v2-Lite-4B or MobiusDM-v2-Pro-4B.",
      footerDesc: "Pure Raw-OHLCV Multimodal Quant Research Workbench (Zero External Indicators)",
      footerDisclaimer: "Research & Educational Use Only · Not Financial Advice",
    },
    zh: {
      refresh: "刷新",
      navTerminal: "推演终端",
      navWatchlist: "多币巡检",
      navModels: "模型管理",
      rangePos: "24H 区间分位",
      atr24: "24H 均波幅",
      volRatio: "6H/72H 量比",
      body1h: "末棒实体",
      m15Delta: "近1H(15M)",
      m15Range: "15M 振幅倍数",
      stageIdle: "待机 · 点击上方按钮启动裸K线深度推演",
      stageInit: "正在编码多周期裸K线序列...",
      stageThink: "阶段 1/3 · 深度思考推演中...",
      stageReport: "阶段 2/3 · 正在撰写定量研判...",
      stageDecision: "阶段 3/3 · 正在锁定裁决参数与双周期胜率...",
      stageDone: "推演完成",
      verdictBadgeIdle: "待机就绪",
      verdictIdleTitle: "尚未生成交易裁决",
      verdictIdleSub: "模型将综合 1H / 15M 原始裸 K 线结构，输出多空胜率、净期望收益与风控挂单价位。",
      expectedNetR: "预期净收益",
      winProb: "1:1.5 校准胜率",
      stopLoss: "标准止损",
      takeProfit: "标准止盈",
      probTitle: "48H / 12H 双周期胜率分布",
      tabStream: "深度推演与研判",
      tabJson: "结构化 JSON",
      copy: "复制 JSON",
      copied: "已复制",
      emptyStream: "点击上方「启动深度推演」，实时观看模型从原始裸 K 线逐字展开推理并输出完整研判。",
      thinkStreaming: "正在深度思考",
      thinkDone: "已完成深度思考",
      lockingMsg: "正在实时解析结构化裁决、挂单价位与 48H/12H 胜率矩阵...",
      symPlaceholder: "搜索或输入任意交易对回车 (如 PEPEUSDT)",
      colVerdict: "裁决建议",
      colDir: "方向",
      wlTitle: "多币种批量巡检看板",
      wlSub: "顺序对多个交易对执行裸 K 线深度推演，点击任意行即可在终端查看完整 K 线挂单与思考过程。",
      wlRun: "开始巡检",
      wlScanning: "巡检中...",
      wlIdle: "待机中 · 输入币种列表后点击「开始巡检」。",
      wlEmpty: "暂无巡检结果。",
      mdTitle: "模型管理与 API 接入",
      mdSub: "直接在 Web 界面完成 MobiusDM-v2-Lite-4B / MobiusDM-v2-Pro-4B 权重下载、一键切换、BF16/4-bit/8-bit 加载与显存释放，无需命令行操作。",
      mdUnload: "卸载释放显存",
      mdLoadTitle: "加载模型（Hugging Face 仓库或本地目录）",
      mdSourceLbl: "模型仓库 ID 或本地权重目录",
      mdQuantLbl: "加载精度 / 量化模式",
      mdDeviceLbl: "计算设备",
      mdLoadBtn: "下载并加载模型",
      mdPresetsTitle: "官方开源版本与已发现本地权重",
      mdApiTitle: "REST 与 SSE 流式接口调用代码",
      noModelMsg: "尚未加载模型 —— 已自动跳转至「模型管理」界面，请一键加载 MobiusDM-v2-Lite-4B 或 MobiusDM-v2-Pro-4B。",
      footerDesc: "原生裸K线多模态量化推演工作台（零外部技术指标）",
      footerDisclaimer: "仅供量化研究与技术交流，不构成投资建议",
    },
  };

  /** Lossless live phrase localization for English mode (preserves 100% of real model numbers verbatim). */
  const ZH_TO_EN_PHRASES = [
    ["裸K线多周期盘面与波动率:", "Multi-Timeframe Raw OHLCV & Volatility:"],
    ["裸K线盘面与BTC大盘相对强弱:", "Raw OHLCV Structure & BTC Relative Strength:"],
    ["48h与12h双周期单调概率推演:", "48H & 12H Dual-Horizon Monotonic Probabilities:"],
    ["标准挂单几何与盈亏测算:", "Standard Bracket Geometry & Cost:"],
    ["核心风险与执行纪律:", "Risk Assessment & Execution Discipline:"],
    ["高位区间上沿压力带", "upper 24h resistance band"],
    ["低位区间下沿支撑带", "lower 24h support band"],
    ["24h区间中轴震荡带", "mid-24h consolidation range"],
    ["6h/24h同向上行", "aligned 6h & 24h upward momentum"],
    ["6h/24h同向下行", "aligned 6h & 24h downward momentum"],
    ["6h/24h分化震荡", "divergent 6h/24h range-bound chop"],
    ["短线明显放量活跃", "elevated short-term volume"],
    ["短线缩量交投偏淡", "contracting muted volume"],
    ["量能维持常态均衡", "balanced normal volume"],
    ["预期未来24h波动率明显扩张", "24h volatility expected to expand"],
    ["预期未来24h波动率趋于收敛", "24h volatility expected to contract"],
    ["预期未来24h波动率维持平稳", "24h volatility expected to stay steady"],
    ["明显强于BTC", "clearly outperforming BTC"],
    ["明显弱于BTC", "clearly underperforming BTC"],
    ["与BTC基本同步", "broadly in line with BTC"],
    ["强于BTC", "outperforming BTC"],
    ["弱于BTC", "underperforming BTC"],
    ["同步BTC", "in line with BTC"],
    ["12h与48h同向共振", "12h and 48h horizons aligned"],
    ["12h与48h短线分歧", "short-term 12h/48h divergence"],
    ["三档单调通过", "monotonicity verified"],
    ["单币模式，", "Single-coin mode: "],
    ["相对BTC24h强弱=", "24h vs BTC relative strength "],
    ["相对BTC=", "vs BTC "],
    ["BTC1h收盘=", "BTC 1h close "],
    ["24h分位=", "24h range percentile "],
    ["24h区间分位=", "24h range pos "],
    ["24h波幅=", "24h ATR "],
    ["24h均波幅=", "24h ATR "],
    ["24h涨跌=", "24h change "],
    ["6h涨跌=", "6h change "],
    ["6h/72h量比=", "6h/72h vol ratio "],
    ["量比=", "vol ratio "],
    ["末棒实体=", "last 1h body "],
    ["近1h(15m)涨跌=", "recent 1h (15m) change "],
    ["6h漂移=", "6h expected drift "],
    ["预期6h收益=", "projected 6h drift "],
    ["预期24h波动对数比=", "projected 24h log-vol ratio "],
    ["最新1h收盘=", " latest 1h close "],
    ["48h多/空单调胜率推演为", "48h Long/Short monotonic win rates: "],
    ["12h短周期多/空单调胜率为", "12h short-horizon Long/Short win rates: "],
    ["48h1:1.5多/空=", "48h 1:1.5 Long/Short "],
    ["12h1:1.5多/空=", "12h 1:1.5 Long/Short "],
    ["隐含EV多/空=", "implied EV Long/Short "],
    ["偏优=", "favored side: "],
    ["优侧=", "favored side: "],
    ["候选优侧=", "favored side "],
    ["主基准档位=", "primary benchmark "],
    ["校准胜率=", "calibrated win prob "],
    ["净期望=", "net EV "],
    ["预期净收益=", "expected net R "],
    ["扣减费滑损耗=", "After deducting fee/slippage drag "],
    ["双边费滑损耗=", "round-trip fee drag "],
    ["费滑=", "fee drag "],
    ["标准1.5ATR止损=", "standard 1.5ATR stop "],
    ["1.5ATR止损=", "1.5ATR stop "],
    ["1:1.5止盈=", "1:1.5 target "],
    ["参考入场=", "Reference entry "],
    ["<=0.01R触发NO_TRADE(0.0x)", "(<= +0.01R floor -> Stand Aside 0.0x)"],
    ["0.01~0.05R触发LIGHT(0.5x)", "(0.01–0.05R tier -> Light Entry 0.5x)"],
    ["0.05~0.10R触发PASS(1.0x)", "(0.05–0.10R tier -> Confirmed Entry 1.0x)"],
    [">=0.10R触发STRONG(1.5x)", "(>= +0.10R tier -> High-Conviction 1.5x)"],
    ["触发NO_TRADE(0.0x)", "-> Stand Aside (0.0x)"],
    ["触发LIGHT(0.5x)", "-> Light Entry (0.5x)"],
    ["触发PASS(1.0x)", "-> Confirmed Entry (1.0x)"],
    ["触发STRONG(1.5x)", "-> High-Conviction Entry (1.5x)"],
    ["NO_TRADE(观望不开仓)", "Stand Aside (Hold Flat)"],
    ["LIGHT(轻仓试探)", "Light Entry (0.5x)"],
    ["PASS(标准放行)", "Confirmed Entry (1.0x)"],
    ["STRONG(高信度加仓)", "High-Conviction Entry (1.5x)"],
    ["做多(LONG)", "LONG"],
    ["做空(SHORT)", "SHORT"],
    ["空仓观望(FLAT)", "FLAT"],
    ["缺乏足够正期望优势，裁决为", " lacks sufficient positive edge after costs; verdict: "],
    ["裁决为", "Verdict: "],
    ["核验裁决=NO_TRADE", "Verified verdict: Stand Aside"],
    ["核验裁决=LIGHT", "Verified verdict: Light Entry"],
    ["核验裁决=PASS", "Verified verdict: Confirmed Entry"],
    ["核验裁决=STRONG", "Verified verdict: High-Conviction Entry"],
    ["执行方向=", "execution stance "],
    ["方向=", "stance "],
    ["仓位系数=", "position sizing "],
    ["仓位=", "size "],
    ["，严格空仓观望等待更优结构。", ". Stay flat and wait for a clearer asymmetric setup."],
    ["严格空仓观望等待更优结构。", "Stay flat and wait for a clearer asymmetric setup."],
    ["，触发止损即判定本笔逻辑失效，严禁抗单。", ". Stop-loss invalidates the thesis immediately; never average down."],
    ["触发止损即判定本笔逻辑失效，严禁抗单。", "Stop-loss invalidates the thesis immediately; never average down."],
    ["入场同步挂好", "Place synchronized bracket orders at "],
    ["纪律锁定，", " bracket locked; "],
    ["止盈", "TP "],
    ["止损", "SL "],
    ["一致。", " confirmed consistent."],
    ["后，", ", "],
    ["（", " ("],
    ["）", ")"],
    ["，", ", "],
    ["、", ", "],
    ["；", "; "],
    ["。", ". "],
    ["与", " & "],
  ].sort((a, b) => b[0].length - a[0].length);

  function translateLiveProseToEn(text) {
    let out = text;
    for (const [zh, en] of ZH_TO_EN_PHRASES) {
      if (out.includes(zh)) out = out.split(zh).join(en);
    }
    return out
      .replace(/[ \t]{2,}/g, " ")
      .replace(/ \,/g, ",")
      .replace(/ \./g, ".")
      .replace(/ ;/g, ";")
      .replace(/ \)/g, ")")
      .replace(/\( /g, "(")
      .trim();
  }

  /** Human-readable high-contrast verdict wording (never raw NO_TRADE / FLAT / cand=SHORT). */
  function describeVerdict(action, side, candidateSide, sizeMult, ev, lang) {
    const act = String(action || "").toUpperCase();
    const cand = String(candidateSide || side || "").toLowerCase();
    const multNum = sizeMult != null ? Number(sizeMult) : 0;
    const isLong = cand === "long";
    const evStr = ev != null ? `${Number(ev) >= 0 ? "+" : ""}${Number(ev).toFixed(4)}R` : "";

    if (lang === "zh") {
      const dirZh = isLong ? "做多" : "做空";
      const biasZh = isLong ? "盘面略偏多" : "盘面略偏空";
      if (act === "NO_TRADE") {
        return {
          cls: "state-wait",
          badge: "风控拦截 · 暂不交易",
          headline: "观望 · 建议空仓",
          sub: `${biasZh}，但扣费净期望 (${evStr || "不足"}) 未达开仓门槛，不建议入场。`,
          shortLbl: "观望空仓",
          dirLbl: isLong ? "偏多(不入场)" : "偏空(不入场)",
        };
      }
      if (act === "LIGHT") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `温和正期望 · 建议仓位 ${multNum.toFixed(1)}x`,
          headline: `轻仓试探 · ${dirZh}`,
          sub: `具备温和正期望优势 (${evStr})，建议轻仓 ${multNum.toFixed(1)}x 参与并同步挂好止损止盈。`,
          shortLbl: `轻仓${dirZh}`,
          dirLbl: dirZh,
        };
      }
      if (act === "PASS") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `标准正期望 · 建议仓位 ${multNum.toFixed(1)}x`,
          headline: `标准开仓 · ${dirZh}`,
          sub: `48H 1:1.5 主基准达标 (${evStr})，建议按标准 ${multNum.toFixed(1)}x 仓位顺势执行。`,
          shortLbl: `标准${dirZh}`,
          dirLbl: dirZh,
        };
      }
      if (act === "STRONG") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `高信度优势 · 建议仓位 ${multNum.toFixed(1)}x`,
          headline: `高信度加仓 · ${dirZh}`,
          sub: `多周期结构共振且期望收益显著 (${evStr})，建议高信度 ${multNum.toFixed(1)}x 执行并严格带止损。`,
          shortLbl: `强信号${dirZh}`,
          dirLbl: dirZh,
        };
      }
    } else {
      const dirEn = isLong ? "Long" : "Short";
      const biasEn = isLong ? "Slight long bias" : "Slight short bias";
      if (act === "NO_TRADE") {
        return {
          cls: "state-wait",
          badge: "RISK FILTER · STAND ASIDE",
          headline: "Stand Aside · Hold Flat",
          sub: `${biasEn}, but net expected return (${evStr || "low"}) does not justify entry after fees.`,
          shortLbl: "Stand Aside",
          dirLbl: isLong ? "Bias Long (Flat)" : "Bias Short (Flat)",
        };
      }
      if (act === "LIGHT") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `MILD EDGE · SIZE ${multNum.toFixed(1)}X`,
          headline: `Light Entry · Go ${dirEn}`,
          sub: `Positive net expected return (${evStr}). Consider ${multNum.toFixed(1)}x starter sizing with hard bracket orders.`,
          shortLbl: `Light ${dirEn}`,
          dirLbl: dirEn,
        };
      }
      if (act === "PASS") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `CONFIRMED EDGE · SIZE ${multNum.toFixed(1)}X`,
          headline: `Confirmed Entry · Go ${dirEn}`,
          sub: `48H 1:1.5 benchmark cleared (${evStr}). Standard ${multNum.toFixed(1)}x execution with synchronized SL/TP.`,
          shortLbl: `Enter ${dirEn}`,
          dirLbl: dirEn,
        };
      }
      if (act === "STRONG") {
        return {
          cls: isLong ? "state-long" : "state-short",
          badge: `HIGH CONVICTION · SIZE ${multNum.toFixed(1)}X`,
          headline: `High-Conviction · Go ${dirEn}`,
          sub: `Strong positive edge (${evStr}) across horizons. High-conviction ${multNum.toFixed(1)}x sizing with strict stop discipline.`,
          shortLbl: `Strong ${dirEn}`,
          dirLbl: dirEn,
        };
      }
    }
    return { cls: "state-idle", badge: "READY", headline: act || "—", sub: "", shortLbl: act || "—", dirLbl: "—" };
  }

  /** Incrementally parse completed fields inside partial <decision_json> as tokens stream (76% -> 100%)! */
  function parsePartialDecisionJson(rawText) {
    const start = rawText.indexOf("<decision_json>");
    if (start === -1) return null;
    const sub = rawText.slice(start + "<decision_json>".length);
    const out = {};
    const strRe = /"([a-z0-9_]+)"\s*:\s*"([^"]+)"/g;
    let m;
    while ((m = strRe.exec(sub)) !== null) out[m[1]] = m[2];
    const numRe = /"([a-z0-9_]+)"\s*:\s*(-?\d+(?:\.\d+)?)(?=\s*[,}])/g;
    while ((m = numRe.exec(sub)) !== null) out[m[1]] = Number(m[2]);
    return Object.keys(out).length ? out : null;
  }

  const state = {
    lang: "zh",
    view: "terminal",
    tf: "1h",
    symbol: "ETHUSDT",
    modelStatus: null,
    bundle: null,
    lastResult: null,
    liveRawAccum: "",
    watchlistRows: new Map(),
    isRunning: false,
    isScanning: false,
    pollTimer: null,
    thinkDoneSec: null,
    partialLinesDrawn: false,
    chart: null,
    candleSeries: null,
    priceLines: [],
  };

  const $ = (id) => document.getElementById(id);

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function fmtPx(v) {
    if (v == null || Number.isNaN(Number(v))) return "—";
    const n = Number(v);
    const a = Math.abs(n);
    if (a >= 1000) return n.toFixed(2);
    if (a >= 10) return n.toFixed(4).replace(/0+$/, "").replace(/\.$/, "");
    if (a >= 0.1) return n.toFixed(5).replace(/0+$/, "").replace(/\.$/, "");
    return n.toFixed(6).replace(/0+$/, "").replace(/\.$/, "");
  }

  function updateRunButtonLabel() {
    if (state.isRunning) {
      $("runBtnLabel").textContent = state.lang === "zh" ? `正在推演 ${state.symbol}...` : `Reasoning on ${state.symbol}...`;
    } else {
      $("runBtnLabel").textContent = state.lang === "zh" ? `启动 ${state.symbol} 深度推演` : `Run Deep-Think on ${state.symbol}`;
    }
  }

  function renderSymbolDropdown(filterText = "") {
    const q = filterText.trim().toUpperCase();
    const list = q ? POPULAR_PAIRS.filter((s) => s.includes(q)) : POPULAR_PAIRS;
    const grid = $("symOptionGrid");
    const items = list.map((s) => `<button class="sym-opt ${s === state.symbol ? "selected" : ""}" data-sym="${s}" type="button">${s}</button>`);
    if (q && !list.includes(q)) {
      const normalized = q.endsWith("USDT") || q.endsWith("USD") ? q : `${q}USDT`;
      items.unshift(`<button class="sym-opt selected" data-sym="${escapeHtml(normalized)}" type="button">+ ${escapeHtml(normalized)}</button>`);
    }
    grid.innerHTML = items.join("");
    grid.querySelectorAll(".sym-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectSymbol(btn.dataset.sym);
      });
    });
  }

  function toggleSymbolDropdown(forceOpen) {
    const dd = $("symDropdown");
    const btn = $("symPickerBtn");
    const willOpen = forceOpen !== undefined ? forceOpen : dd.classList.contains("hidden");
    dd.classList.toggle("hidden", !willOpen);
    btn.setAttribute("aria-expanded", String(willOpen));
    if (willOpen) {
      $("symSearchInput").value = "";
      renderSymbolDropdown("");
      setTimeout(() => $("symSearchInput").focus(), 20);
    }
  }

  async function selectSymbol(sym) {
    const clean = String(sym || "ETHUSDT").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
    if (!clean) return;
    state.symbol = clean.endsWith("USDT") || clean.endsWith("USD") ? clean : `${clean}USDT`;
    $("symPickerText").textContent = state.symbol;
    toggleSymbolDropdown(false);
    updateRunButtonLabel();
    await loadMarket();
  }

  function extractLiveStreams(rawText) {
    let thinkText = "";
    let reportText = "";
    let thinkClosed = false;
    let reportStarted = false;

    const thStart = rawText.indexOf("<mobius_think>");
    const thEnd = rawText.indexOf("</mobius_think>");
    if (thStart !== -1) {
      const from = thStart + "<mobius_think>".length;
      if (thEnd !== -1) {
        thinkText = rawText.slice(from, thEnd).trim();
        thinkClosed = true;
      } else {
        thinkText = rawText.slice(from).replace(/^\n+/, "");
      }
    } else if (rawText.length > 0 && !"<mobius_think>".startsWith(rawText)) {
      thinkText = rawText;
    }

    const repStart = rawText.indexOf("<mobiusdm_report>");
    const repEnd = rawText.indexOf("</mobiusdm_report>");
    if (repStart !== -1) {
      reportStarted = true;
      const from = repStart + "<mobiusdm_report>".length;
      if (repEnd !== -1) {
        reportText = rawText.slice(from, repEnd).trim();
      } else {
        reportText = rawText.slice(from).replace(/^\n+/, "");
      }
    }

    let cleanThink = thinkText
      .replace(/<\/[a-z_]*$/i, "")
      .replace(/步骤[1-6]\[[^\]]+\][:：]\s*/g, "• ")
      .replace(/步骤[1-6](?:\[[^\]]*)?$/g, "• ");
    let cleanReport = reportText
      .replace(/<\/[a-z_]*$/i, "")
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
      .join("\n\n");

    if (state.lang === "en") {
      cleanThink = translateLiveProseToEn(cleanThink);
      cleanReport = translateLiveProseToEn(cleanReport);
    }
    return { cleanThink, cleanReport, thinkClosed, reportStarted };
  }

  function renderLiveProse(rawText, streaming, elapsedSec) {
    const dict = I18N[state.lang];
    const { cleanThink, cleanReport, thinkClosed, reportStarted } = extractLiveStreams(rawText);

    if (!cleanThink && !cleanReport && !streaming) {
      $("streamEmptyState").classList.remove("hidden");
      $("thinkDrawer").classList.add("hidden");
      $("reportProse").classList.add("hidden");
      $("lockingNotice").classList.add("hidden");
      return;
    }

    $("streamEmptyState").classList.add("hidden");
    const drawer = $("thinkDrawer");
    drawer.classList.remove("hidden");

    if (streaming && !thinkClosed) {
      drawer.classList.add("streaming");
      drawer.classList.remove("done");
      $("thinkSummaryText").textContent = `${dict.thinkStreaming} · ${Number(elapsedSec || 0).toFixed(1)}s`;
      $("thinkProse").innerHTML = `${escapeHtml(cleanThink)}<span class="cursor-blink"></span>`;
    } else {
      if (state.thinkDoneSec === null && elapsedSec) state.thinkDoneSec = elapsedSec;
      drawer.classList.remove("streaming");
      drawer.classList.add("done");
      const secLabel = state.thinkDoneSec ? ` (${Number(state.thinkDoneSec).toFixed(1)}s)` : "";
      $("thinkSummaryText").textContent = `${dict.thinkDone}${secLabel}`;
      $("thinkProse").textContent = cleanThink;
    }

    const repEl = $("reportProse");
    const reportClosed = rawText.includes("</mobiusdm_report>");
    if (reportStarted || cleanReport) {
      repEl.classList.remove("hidden");
      const showRepCursor = streaming && !reportClosed;
      repEl.innerHTML = showRepCursor
        ? `${escapeHtml(cleanReport)}<span class="cursor-blink"></span>`
        : escapeHtml(cleanReport);
    } else {
      repEl.classList.add("hidden");
    }

    // Show active locking banner during final Stage 3 (<decision_json> streaming) so user sees why progress finishes 76% -> 100%!
    const lockEl = $("lockingNotice");
    if (streaming && reportClosed) {
      lockEl.classList.remove("hidden");
      $("lockingText").textContent = dict.lockingMsg;
    } else {
      lockEl.classList.add("hidden");
    }

    if (streaming) {
      const body = $("inspectorBody");
      body.scrollTop = body.scrollHeight;
    }
  }

  function renderVerdictBanner(dec, revealAnim = false) {
    if (!dec) return;
    const banner = $("verdictHeader");
    const v = describeVerdict(dec.action, dec.side, dec.candidate_side, dec.size_multiplier, dec.expected_net_r, state.lang);
    banner.className = `verdict-banner ${v.cls}`;
    $("verdictBadge").textContent = v.badge;
    $("vAction").textContent = v.headline;
    $("vSide").textContent = v.sub;

    if (dec.expected_net_r != null) {
      const ev = Number(dec.expected_net_r);
      $("vEv").textContent = `${ev >= 0 ? "+" : ""}${ev.toFixed(4)}R`;
      $("vEv").className = `mono ${ev > 0.01 ? "long-txt" : "muted"}`;
    }
    if (dec.best_win_prob != null) {
      $("vProb").textContent = `${(Number(dec.best_win_prob) * 100).toFixed(2)}%`;
    }
    if (dec.sl_price != null) {
      $("vSl").textContent = dec.sl_pct != null ? `${fmtPx(dec.sl_price)} (${Number(dec.sl_pct).toFixed(2)}%)` : fmtPx(dec.sl_price);
    }
    if (dec.tp_price != null) {
      $("vTp").textContent = dec.tp_pct != null ? `${fmtPx(dec.tp_price)} (${Number(dec.tp_pct).toFixed(2)}%)` : fmtPx(dec.tp_price);
    }
    if (revealAnim) {
      banner.classList.remove("reveal");
      void banner.offsetWidth;
      banner.classList.add("reveal");
    }
  }

  function setProgress(pct, stageText, pulsing) {
    const clamped = Math.max(0, Math.min(100, Number(pct || 0)));
    $("progressFill").style.width = `${clamped}%`;
    $("progressFill").classList.toggle("pulsing", !!pulsing);
    $("progressPct").textContent = `${Math.round(clamped)}%`;
    $("progressStage").textContent = stageText;
    $("progressStage").className = pulsing ? "mono" : "muted";
    $("progressPct").className = pulsing ? "mono" : "muted";
  }

  function switchView(viewName) {
    state.view = viewName;
    document.querySelectorAll(".rail-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === viewName));
    document.querySelectorAll(".view-pane").forEach((p) => p.classList.toggle("active", p.id === `view-${viewName}`));
    if (viewName === "terminal" && state.bundle) setTimeout(renderChart, 40);
    if (viewName === "models") refreshModelStatus();
  }

  function activateTab(tabName) {
    document.querySelectorAll(".itab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabName}`));
    $("copyJsonBtn").classList.toggle("hidden", tabName !== "json");
  }

  function applyI18n() {
    const dict = I18N[state.lang];
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });
    $("symSearchInput").placeholder = dict.symPlaceholder;
    $("langBtn").textContent = state.lang === "en" ? "中文" : "EN";
    updateRunButtonLabel();
    if (!state.isScanning) $("runWlBtn").textContent = dict.wlRun;
    if (state.modelStatus) renderPresets(state.modelStatus);
    if (state.lastResult) {
      renderVerdictBanner(state.lastResult.decision, false);
      renderLiveProse(state.lastResult.raw_text || "", false, state.lastResult.latency_sec);
      $("progressStage").textContent = dict.stageDone;
    } else if (state.isRunning && state.liveRawAccum) {
      renderLiveProse(state.liveRawAccum, true, 0);
    }
    renderWatchlistTable();
  }

  function clearPriceLines() {
    if (!state.candleSeries) return;
    state.priceLines.forEach((pl) => { try { state.candleSeries.removePriceLine(pl); } catch (_) {} });
    state.priceLines = [];
  }

  function initLightweightChart() {
    if (typeof window.LightweightCharts === "undefined") return false;
    const container = $("chartContainer");
    if (state.chart) {
      state.chart.applyOptions({ width: container.clientWidth, height: container.clientHeight });
      return true;
    }
    const chart = window.LightweightCharts.createChart(container, {
      layout: { background: { color: "#090b0e" }, textColor: "#8a95a6", fontFamily: "'JetBrains Mono', monospace", fontSize: 11 },
      grid: { vertLines: { color: "#12161e" }, horzLines: { color: "#12161e" } },
      crosshair: { vertLine: { color: "#2a3342", width: 1, style: 2 }, horzLine: { color: "#2a3342", width: 1, style: 2 } },
      rightPriceScale: { borderColor: "#1c222d" },
      timeScale: { borderColor: "#1c222d", timeVisible: true, secondsVisible: false },
    });
    const series = chart.addCandlestickSeries({
      upColor: "#10b981", downColor: "#f43f5e", borderVisible: false, wickUpColor: "#10b981", wickDownColor: "#f43f5e",
    });
    state.chart = chart;
    state.candleSeries = series;
    new ResizeObserver(() => {
      if (container.clientWidth > 0 && container.clientHeight > 0) {
        chart.applyOptions({ width: container.clientWidth, height: container.clientHeight });
      }
    }).observe(container);
    return true;
  }

  function drawChartPriceLines(dec) {
    if (!state.candleSeries || !state.bundle || !dec || !dec.sl_price || !dec.tp_price) return;
    clearPriceLines();
    const entryPx = state.bundle.candles_1h[state.bundle.candles_1h.length - 1].close;
    state.priceLines.push(
      state.candleSeries.createPriceLine({ price: entryPx, color: "#2dd4bf", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "ENTRY" }),
      state.candleSeries.createPriceLine({ price: Number(dec.tp_price), color: "#10b981", lineWidth: 1, lineStyle: 0, axisLabelVisible: true, title: "TP 1:1.5" }),
      state.candleSeries.createPriceLine({ price: Number(dec.sl_price), color: "#f43f5e", lineWidth: 1, lineStyle: 0, axisLabelVisible: true, title: "SL 1.5ATR" })
    );
  }

  function renderFallbackCanvas(candles) {
    const canvas = $("fallbackCanvas");
    $("chartContainer").classList.add("hidden");
    canvas.classList.remove("hidden");
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.parentElement.getBoundingClientRect();
    canvas.width = Math.max(300, Math.floor(rect.width * dpr));
    canvas.height = Math.max(220, Math.floor(rect.height * dpr));
    const ctx = canvas.getContext("2d");
    ctx.scale(dpr, dpr);
    const W = rect.width, H = rect.height;
    ctx.fillStyle = "#090b0e";
    ctx.fillRect(0, 0, W, H);
    const view = candles.slice(-120);
    let hi = -Infinity, lo = Infinity;
    for (const c of view) { hi = Math.max(hi, c.high); lo = Math.min(lo, c.low); }
    const pad = (hi - lo) * 0.08 || 1;
    hi += pad; lo -= pad;
    const yOf = (p) => 24 + ((hi - p) / (hi - lo)) * (H - 44);
    const stepX = (W - 70) / Math.max(1, view.length);
    view.forEach((c, i) => {
      const x = 14 + i * stepX + stepX * 0.5;
      const up = c.close >= c.open;
      ctx.strokeStyle = up ? "#10b981" : "#f43f5e";
      ctx.fillStyle = ctx.strokeStyle;
      ctx.beginPath(); ctx.moveTo(x, yOf(c.high)); ctx.lineTo(x, yOf(c.low)); ctx.stroke();
      const y1 = yOf(Math.max(c.open, c.close)), y2 = yOf(Math.min(c.open, c.close));
      ctx.fillRect(x - Math.max(1.5, stepX * 0.32), y1, Math.max(3, stepX * 0.64), Math.max(1.5, y2 - y1));
    });
  }

  function renderChart() {
    if (!state.bundle) return;
    const candles = state.tf === "1h" ? state.bundle.candles_1h : state.bundle.candles_15m;
    if (!candles || !candles.length) return;
    const last = candles[candles.length - 1];
    const ref24 = state.bundle.candles_1h[Math.max(0, state.bundle.candles_1h.length - 25)];
    const ret24 = ((last.close / Math.max(ref24.close, 1e-12)) - 1) * 100;
    $("symPickerText").textContent = state.bundle.symbol;
    $("chartClose").textContent = fmtPx(last.close);
    $("chartDelta").textContent = `${ret24 >= 0 ? "+" : ""}${ret24.toFixed(2)}%`;
    $("chartDelta").className = `ticker-delta mono ${ret24 >= 0 ? "long-txt" : "short-txt"}`;
    const btcTag = state.bundle.btc_candles_1h ? " · +BTC" : "";
    $("feedStatus").textContent = `${state.bundle.source_used.toUpperCase()} · ${state.tf.toUpperCase()}${btcTag}`;
    $("chartLegend").textContent = `O ${fmtPx(last.open)}  H ${fmtPx(last.high)}  L ${fmtPx(last.low)}  C ${fmtPx(last.close)}`;

    const dec = state.lastResult && state.lastResult.decision ? state.lastResult.decision : null;
    if (initLightweightChart()) {
      $("fallbackCanvas").classList.add("hidden");
      $("chartContainer").classList.remove("hidden");
      state.candleSeries.setData(candles.map((c) => ({ time: c.time, open: c.open, high: c.high, low: c.low, close: c.close })));
      clearPriceLines();
      if (dec) drawChartPriceLines(dec);
      state.chart.timeScale().fitContent();
    } else {
      renderFallbackCanvas(candles);
    }
  }

  function renderAnchor(anchor) {
    if (!anchor) return;
    $("mRangePos").textContent = `${Number(anchor.range_pos_24h_pct).toFixed(1)}%`;
    $("mAtr24").textContent = `${Number(anchor.atr24_pct).toFixed(2)}%`;
    $("mVolRatio").textContent = `${Number(anchor.vol_ratio_6_72).toFixed(2)}x`;
    const b = Number(anchor.last_1h_body_pct);
    $("mBody1h").textContent = `${b >= 0 ? "+" : ""}${b.toFixed(1)}%`;
    $("mBody1h").className = `metric-v mono ${b >= 0 ? "long-txt" : "short-txt"}`;
    const m15 = Number(anchor.ret_15m_1h_pct);
    $("m15Delta").textContent = `${m15 >= 0 ? "+" : ""}${m15.toFixed(2)}%`;
    $("m15Delta").className = `metric-v mono ${m15 >= 0 ? "long-txt" : "short-txt"}`;
    if (anchor.m15_range_ratio !== undefined) {
      $("m15Range").textContent = `${Number(anchor.m15_range_ratio).toFixed(2)}x`;
    }
  }

  function renderProbabilities(dec) {
    if (!dec) return;
    const rows = [
      ["p_1r", dec.p_long_1r, dec.p_short_1r],
      ["p_15r", dec.p_long_15r, dec.p_short_15r],
      ["p_2r", dec.p_long_2r, dec.p_short_2r],
      ["p12_1r", dec.p12h_long_1r, dec.p12h_short_1r],
      ["p12_15r", dec.p12h_long_15r, dec.p12h_short_15r],
    ];
    for (const [tier, pl, ps] of rows) {
      if (pl == null && ps == null) continue;
      const rowEl = document.querySelector(`.prob-mini-row[data-tier="${tier}"]`);
      if (!rowEl) continue;
      const pL = Math.max(0, Math.min(1, Number(pl || 0)));
      const pS = Math.max(0, Math.min(1, Number(ps || 0)));
      rowEl.querySelector(".bar-long .bar-fill").style.width = `${(pL * 100).toFixed(1)}%`;
      rowEl.querySelector(".bar-short .bar-fill").style.width = `${(pS * 100).toFixed(1)}%`;
      rowEl.querySelector(".pm-nums").innerHTML =
        `<span class="long-txt">${pl != null ? (pL * 100).toFixed(1) : "—"}</span>/<span class="short-txt">${ps != null ? (pS * 100).toFixed(1) : "—"}%</span>`;
    }
  }

  function resetProbabilities() {
    document.querySelectorAll(".prob-mini-row").forEach((rowEl) => {
      rowEl.querySelector(".bar-long .bar-fill").style.width = "0%";
      rowEl.querySelector(".bar-short .bar-fill").style.width = "0%";
      rowEl.querySelector(".pm-nums").textContent = "— / —";
    });
  }

  function renderFinalResult(res) {
    state.lastResult = res;
    if (res.market_anchor) renderAnchor(res.market_anchor);
    renderLiveProse(res.raw_text || "", false, res.latency_sec);
    const dec = res.decision || {};
    renderVerdictBanner(dec, true);
    $("streamTimer").textContent = `${Number(res.latency_sec || 0).toFixed(2)}s`;
    $("streamTokens").textContent = `${res.generated_tokens || 0} tok`;
    $("streamSpeed").textContent = `${Number(res.tokens_per_sec || 0).toFixed(1)} tok/s`;
    setProgress(100, I18N[state.lang].stageDone, false);
    renderProbabilities(dec);
    renderChart();
    $("jsonOutput").textContent = JSON.stringify(dec, null, 2);
  }

  function renderPresets(st) {
    const list = $("presetList");
    const items = [];
    for (const p of (st.presets || [])) {
      const desc = state.lang === "zh" ? p.description_zh : p.description_en;
      const modeTag = p.requires_btc ? "Target + BTC" : "Single-Coin";
      items.push(`
        <div class="preset-item">
          <div>
            <div class="preset-name mono">${escapeHtml(p.name)}</div>
            <div class="preset-meta">${escapeHtml(desc)} · ${modeTag} · BF16 ~${p.vram_bf16_gb}GB / 4-bit ~${p.vram_4bit_gb}GB</div>
          </div>
          <button class="btn-ghost mono preset-pick" data-ref="${escapeHtml(p.repo_id)}" type="button">${state.lang === "zh" ? "一键加载" : "Load"}</button>
        </div>
      `);
    }
    for (const loc of (st.local_models || [])) {
      items.push(`
        <div class="preset-item">
          <div>
            <div class="preset-name mono">${escapeHtml(loc.label)}</div>
            <div class="preset-meta mono">${escapeHtml(loc.path)}</div>
          </div>
          <button class="btn-ghost mono preset-pick" data-ref="${escapeHtml(loc.path)}" type="button">${state.lang === "zh" ? "加载本地" : "Load Local"}</button>
        </div>
      `);
    }
    list.innerHTML = items.join("");
    list.querySelectorAll(".preset-pick").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("mdModelInput").value = btn.dataset.ref;
        triggerLoadModel();
      });
    });
  }

  function renderApiSnippets() {
    const origin = window.location.origin;
    $("apiSnippetBox").textContent = `# 1. Live Token-by-Token SSE Stream (auto-fetches BTCUSDT when v2-Pro is active)
curl -N -X POST ${origin}/v1/analyze/stream \\
  -H "Content-Type: application/json" \\
  -d '{"symbol":"ETHUSDT","source":"binance"}'

# 2. Synchronous Complete JSON Decision
curl -s -X POST ${origin}/v1/analyze \\
  -H "Content-Type: application/json" \\
  -d '{"symbol":"SOLUSDT","source":"binance"}'

# 3. Switch / Load Weights via API (v2-Lite-4B or v2-Pro-4B)
curl -s -X POST ${origin}/api/models/load \\
  -H "Content-Type: application/json" \\
  -d '{"model_ref":"MobiusQuant/MobiusDM-v2-Pro-4B","quant":"bf16","device":"auto"}'`;
  }

  async function refreshModelStatus() {
    const r = await fetch("/api/models/status");
    const st = await r.json();
    state.modelStatus = st;

    const dot = $("runtimeDot");
    const meta = $("runtimeMeta");
    const active = st.active_model;
    if (st.state === "ready" && active) {
      dot.className = "status-dot ready";
      const btcSuffix = active.requires_btc ? " +BTC" : "";
      meta.textContent = `${active.version_tag}${btcSuffix} · ${active.quant} · ${active.device}`;
    } else if (st.state === "loading") {
      dot.className = "status-dot loading";
      meta.textContent = `LOADING ${st.loading_target || "..."}`;
    } else if (st.state === "error") {
      dot.className = "status-dot error";
      meta.textContent = "LOAD ERROR (CLICK)";
    } else {
      dot.className = "status-dot";
      meta.textContent = state.lang === "zh" ? "未加载模型 (点击加载)" : "NO MODEL (CLICK TO LOAD)";
    }

    $("mdState").textContent = String(st.state || "unloaded").toUpperCase();
    $("mdActive").textContent = active ? active.model_name : "NONE";
    $("mdQuantDev").textContent = active ? `${active.quant} / ${active.device}` : "—";
    const hw = st.hardware || {};
    $("mdHardware").textContent = hw.device_name || "CPU";
    $("mdVram").textContent = hw.vram_total_mb ? `${(hw.vram_allocated_mb / 1024).toFixed(2)} / ${(hw.vram_total_mb / 1024).toFixed(1)} GB` : "CPU Mode";
    if (active) {
      const nTok = (active.patcher && active.patcher.n_soft_tokens) || (active.requires_btc ? 97 : 65);
      $("mdPatcher").textContent = active.requires_btc
        ? `${nTok} Soft Tokens · Target+BTC · Single 4B`
        : `${nTok} Soft Tokens · Single-Coin · Single 4B`;
      if (active.requires_btc && state.bundle && !state.bundle.btc_candles_1h && !state.isRunning) {
        loadMarket().catch(() => {});
      }
    } else {
      $("mdPatcher").textContent = "65 / 97 Soft Tokens · Single 4B";
    }

    const errBanner = $("mdErrorBanner");
    if (st.last_error) {
      errBanner.textContent = `Load Error: ${st.last_error}`;
      errBanner.classList.remove("hidden");
    } else {
      errBanner.classList.add("hidden");
    }

    $("loadModelBtn").disabled = st.state === "loading";
    $("unloadModelBtn").disabled = !st.loaded || st.state === "loading";
    renderPresets(st);

    if (st.state === "loading") {
      if (!state.pollTimer) state.pollTimer = setInterval(refreshModelStatus, 1800);
    } else if (state.pollTimer) {
      clearInterval(state.pollTimer);
      state.pollTimer = null;
    }
  }

  async function triggerLoadModel() {
    const model_ref = $("mdModelInput").value.trim();
    if (!model_ref) return;
    await fetch("/api/models/load", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model_ref, quant: $("mdQuantSelect").value, device: $("mdDeviceSelect").value }),
    });
    await refreshModelStatus();
  }

  async function triggerUnloadModel() {
    await fetch("/api/models/unload", { method: "POST" });
    await refreshModelStatus();
  }

  function ensureModelLoaded() {
    if (!state.modelStatus || !state.modelStatus.loaded) {
      switchView("models");
      const errBanner = $("mdErrorBanner");
      errBanner.textContent = I18N[state.lang].noModelMsg;
      errBanner.classList.remove("hidden");
      return false;
    }
    return true;
  }

  async function loadMarket() {
    const src = $("sourceSelect").value;
    $("feedStatus").textContent = "Loading...";
    const r = await fetch(`/api/market/ohlcv?symbol=${encodeURIComponent(state.symbol)}&source=${encodeURIComponent(src)}`);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    state.bundle = await r.json();
    state.symbol = state.bundle.symbol;
    state.lastResult = null;
    updateRunButtonLabel();
    renderChart();
  }

  function buildPayloadFromBundle() {
    const payload = {
      symbol: state.bundle.symbol,
      source: state.bundle.source_used === "offline_fallback" ? "offline" : $("sourceSelect").value,
      timestamp_utc: state.bundle.timestamp_utc,
      ohlcv_1h: state.bundle.candles_1h.map((c) => [c.open, c.high, c.low, c.close, c.volume]),
      ohlcv_15m: state.bundle.candles_15m.map((c) => [c.open, c.high, c.low, c.close, c.volume]),
    };
    if (state.modelStatus && state.modelStatus.active_model && state.modelStatus.active_model.requires_btc && state.bundle.btc_candles_1h) {
      payload.btc_1h = state.bundle.btc_candles_1h.map((c) => [c.open, c.high, c.low, c.close, c.volume]);
      payload.btc_15m = state.bundle.btc_candles_15m.map((c) => [c.open, c.high, c.low, c.close, c.volume]);
    }
    return payload;
  }

  async function runDeepThinkStream() {
    if (state.isRunning) return;
    if (!ensureModelLoaded()) return;
    switchView("terminal");
    activateTab("stream");
    state.isRunning = true;
    state.lastResult = null;
    state.liveRawAccum = "";
    state.thinkDoneSec = null;
    state.partialLinesDrawn = false;

    const dict = I18N[state.lang];
    $("runBtn").disabled = true;
    updateRunButtonLabel();
    resetProbabilities();
    clearPriceLines();

    const banner = $("verdictHeader");
    banner.className = "verdict-banner state-thinking";
    $("verdictBadge").textContent = state.lang === "zh" ? "推演进行中" : "ANALYZING";
    $("vAction").textContent = state.lang === "zh" ? `正在深度推演 ${state.symbol}...` : `Analyzing ${state.symbol}...`;
    $("vSide").textContent = dict.stageInit;
    $("vEv").textContent = "—";
    $("vProb").textContent = "—";
    $("vSl").textContent = "—";
    $("vTp").textContent = "—";
    $("streamTimer").textContent = "0.0s";
    $("streamTokens").textContent = "0 tok";
    $("streamSpeed").textContent = "— tok/s";
    $("thinkDrawer").open = true;
    setProgress(3, dict.stageInit, true);

    const needsBtc = !!(state.modelStatus && state.modelStatus.active_model && state.modelStatus.active_model.requires_btc);
    if (!state.bundle || (needsBtc && (!state.bundle.btc_candles_1h || !state.bundle.btc_candles_15m))) {
      await loadMarket();
    }
    const payload = buildPayloadFromBundle();

    try {
      const resp = await fetch("/v1/analyze/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!resp.ok || !resp.body) {
        const errTxt = await resp.text();
        throw new Error(errTxt || `HTTP ${resp.status}`);
      }
      const reader = resp.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let sseBuf = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        sseBuf += decoder.decode(value, { stream: true });
        const frames = sseBuf.split("\n\n");
        sseBuf = frames.pop() || "";

        for (const frame of frames) {
          const dataLine = frame.split("\n").find((l) => l.startsWith("data: "));
          if (!dataLine) continue;
          const ev = JSON.parse(dataLine.slice(6));
          const liveDict = I18N[state.lang];
          if (ev.event === "anchor") {
            renderAnchor(ev.market_anchor);
            setProgress(5, liveDict.stageThink, true);
            renderLiveProse("", true, 0);
          } else if (ev.event === "delta") {
            state.liveRawAccum += ev.delta;
            const elSec = Number(ev.elapsed_sec || 0);
            const toks = Number(ev.approx_tokens || 0);
            const tps = ev.tokens_per_sec != null ? Number(ev.tokens_per_sec) : (toks / Math.max(elSec, 0.1));
            const pct = ev.progress_pct != null ? Number(ev.progress_pct) : Math.min(99, (toks / 1170) * 100);

            $("streamTimer").textContent = `${elSec.toFixed(1)}s`;
            $("streamTokens").textContent = `${toks} tok`;
            $("streamSpeed").textContent = `${tps.toFixed(1)} tok/s`;

            let stageLbl = liveDict.stageThink;
            if (ev.phase === "report") stageLbl = liveDict.stageReport;
            else if (ev.phase === "decision") stageLbl = liveDict.stageDecision;
            setProgress(Math.max(5, pct), stageLbl, true);

            renderLiveProse(state.liveRawAccum, true, elSec);

            // Live incremental extraction during Stage 3 (<decision_json>) so Verdict, SL/TP & Prob bars pop in live!
            if (ev.phase === "decision") {
              const pdec = parsePartialDecisionJson(state.liveRawAccum);
              if (pdec) {
                if (pdec.action && pdec.candidate_side) renderVerdictBanner(pdec, false);
                if (!state.partialLinesDrawn && pdec.sl_price && pdec.tp_price) {
                  drawChartPriceLines(pdec);
                  state.partialLinesDrawn = true;
                }
                renderProbabilities(pdec);
                $("jsonOutput").textContent = JSON.stringify(pdec, null, 2);
              }
            }
          } else if (ev.event === "done") {
            renderFinalResult(ev.result);
          } else if (ev.event === "error") {
            throw new Error(ev.message || "Stream error");
          }
        }
      }
    } catch (err) {
      banner.className = "verdict-banner state-short";
      $("verdictBadge").textContent = "ERROR";
      $("vAction").textContent = state.lang === "zh" ? "推演异常中断" : "Inference Error";
      $("vSide").textContent = String(err.message || err);
      setProgress(0, String(err.message || err), false);
    } finally {
      state.isRunning = false;
      $("runBtn").disabled = false;
      updateRunButtonLabel();
    }
  }

  function renderWatchlistTable() {
    const tbody = $("wlTableBody");
    if (!state.watchlistRows.size) {
      tbody.innerHTML = `<tr><td colspan="9" class="muted">${I18N[state.lang].wlEmpty}</td></tr>`;
      return;
    }
    const rows = Array.from(state.watchlistRows.values());
    tbody.innerHTML = rows.map((entry) => {
      const r = entry.result;
      const d = (r && r.decision) || {};
      const v = describeVerdict(d.action, d.side, d.candidate_side, d.size_multiplier, d.expected_net_r, state.lang);
      const ev = d.expected_net_r != null ? `${Number(d.expected_net_r) >= 0 ? "+" : ""}${Number(d.expected_net_r).toFixed(4)}R` : "—";
      const prob = d.best_win_prob != null ? `${(Number(d.best_win_prob) * 100).toFixed(2)}%` : "—";
      const actCls = d.action === "NO_TRADE" ? "muted" : (d.candidate_side === "long" ? "long-txt" : "short-txt");
      return `
        <tr>
          <td><strong>${escapeHtml(entry.symbol)}</strong></td>
          <td class="${actCls}"><strong>${escapeHtml(v.shortLbl)}</strong></td>
          <td>${escapeHtml(v.dirLbl)}</td>
          <td>${prob}</td>
          <td class="${Number(d.expected_net_r) > 0.01 ? "long-txt" : "muted"}">${ev}</td>
          <td class="short-txt">${fmtPx(d.sl_price)}</td>
          <td class="long-txt">${fmtPx(d.tp_price)}</td>
          <td>${r ? `${r.latency_sec}s` : "—"}</td>
          <td><button class="btn-ghost mono wl-inspect" data-sym="${escapeHtml(entry.symbol)}" type="button">${state.lang === "zh" ? "查看" : "Inspect"}</button></td>
        </tr>
      `;
    }).join("");

    tbody.querySelectorAll(".wl-inspect").forEach((btn) => {
      btn.addEventListener("click", () => {
        const entry = state.watchlistRows.get(btn.dataset.sym);
        if (!entry) return;
        state.symbol = entry.symbol;
        $("symPickerText").textContent = entry.symbol;
        updateRunButtonLabel();
        state.bundle = entry.bundle;
        state.thinkDoneSec = null;
        switchView("terminal");
        renderFinalResult(entry.result);
      });
    });
  }

  async function runWatchlistScan() {
    if (state.isScanning) return;
    if (!ensureModelLoaded()) return;
    const symbols = $("wlSymbolsInput").value.split(/[\s,;]+/).map((s) => s.trim().toUpperCase()).filter(Boolean);
    if (!symbols.length) return;

    state.isScanning = true;
    state.watchlistRows.clear();
    renderWatchlistTable();
    $("runWlBtn").disabled = true;
    $("runWlBtn").textContent = I18N[state.lang].wlScanning;

    try {
      const resp = await fetch("/v1/watchlist/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbols, source: $("sourceSelect").value }),
      });
      if (!resp.ok || !resp.body) throw new Error(`HTTP ${resp.status}`);
      const reader = resp.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buf = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const frames = buf.split("\n\n");
        buf = frames.pop() || "";
        for (const frame of frames) {
          const line = frame.split("\n").find((l) => l.startsWith("data: "));
          if (!line) continue;
          const ev = JSON.parse(line.slice(6));
          if (ev.event === "symbol_start") {
            $("wlProgress").textContent = `[${ev.index}/${ev.total}] ${state.lang === "zh" ? "正在推演" : "Analyzing"} ${ev.symbol}...`;
          } else if (ev.event === "symbol_done") {
            state.watchlistRows.set(ev.symbol, { symbol: ev.symbol, bundle: ev.bundle, result: ev.result });
            renderWatchlistTable();
          } else if (ev.event === "watchlist_done") {
            $("wlProgress").textContent = state.lang === "zh"
              ? `全部 ${ev.total}/${ev.total} 个交易对巡检完成，点击任意行「查看」即可进入终端。`
              : `Completed ${ev.total}/${ev.total} symbols. Click Inspect on any row to view full chart & reasoning.`;
          }
        }
      }
    } catch (err) {
      $("wlProgress").textContent = `Scan error: ${err.message || err}`;
    } finally {
      state.isScanning = false;
      $("runWlBtn").disabled = false;
      $("runWlBtn").textContent = I18N[state.lang].wlRun;
    }
  }

  document.addEventListener("DOMContentLoaded", async () => {
    document.querySelectorAll(".rail-btn").forEach((b) => b.addEventListener("click", () => switchView(b.dataset.view)));
    document.querySelectorAll(".itab").forEach((b) => b.addEventListener("click", () => activateTab(b.dataset.tab)));
    $("modelBadgeBtn").addEventListener("click", () => switchView("models"));

    // Custom Clickable Symbol Picker events
    $("symPickerBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      toggleSymbolDropdown();
    });
    $("symSearchInput").addEventListener("input", (e) => renderSymbolDropdown(e.target.value));
    $("symSearchInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.target.value.trim()) {
        e.preventDefault();
        selectSymbol(e.target.value.trim());
      } else if (e.key === "Escape") {
        toggleSymbolDropdown(false);
      }
    });
    document.addEventListener("click", (e) => {
      if (!$("symPicker").contains(e.target)) toggleSymbolDropdown(false);
    });

    $("tf1hBtn").addEventListener("click", () => { state.tf = "1h"; $("tf1hBtn").classList.add("active"); $("tf15mBtn").classList.remove("active"); renderChart(); });
    $("tf15mBtn").addEventListener("click", () => { state.tf = "15m"; $("tf15mBtn").classList.add("active"); $("tf1hBtn").classList.remove("active"); renderChart(); });
    $("langBtn").addEventListener("click", () => { state.lang = state.lang === "en" ? "zh" : "en"; applyI18n(); });

    $("refreshFeedBtn").addEventListener("click", loadMarket);
    $("sourceSelect").addEventListener("change", loadMarket);
    $("runBtn").addEventListener("click", runDeepThinkStream);
    $("runWlBtn").addEventListener("click", runWatchlistScan);
    $("loadModelBtn").addEventListener("click", triggerLoadModel);
    $("unloadModelBtn").addEventListener("click", triggerUnloadModel);

    $("copyJsonBtn").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("jsonOutput").textContent);
        $("copyJsonBtn").textContent = I18N[state.lang].copied;
        setTimeout(() => { $("copyJsonBtn").textContent = I18N[state.lang].copy; }, 1200);
      } catch (_) {}
    });

    renderSymbolDropdown("");
    applyI18n();
    renderApiSnippets();
    await refreshModelStatus();
    await loadMarket();
  });
})();
