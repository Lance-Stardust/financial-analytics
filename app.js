import {drawSparkline, renderChart} from "./charts.js";

const icons = {
  brand: '<path d="M4 19V9m5 10v-6m5 6V8m5 11V4M3 20h18M4 9l5 4 5-5 5-4"/>',
  dashboard: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  table: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 9v11m0-5h12"/>',
  profit: '<path d="M4 20V5m0 15h16m-11-4v-3m5 3V9m5 7V6"/>',
  growth: '<path d="m3 17 6-6 4 4 7-8m-5 0h5v5"/>',
  shield: '<path d="M12 22s7-3 7-9V5l-7-3-7 3v8c0 6 7 9 7 9Z"/><path d="m9 12 2 2 4-4"/>',
  cash: '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18m-14 5h4"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5m-18 4 9 5 9-5"/>',
  note: '<path d="M6 3h9l4 4v14H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Zm8 0v5h5M8 12h7m-7 4h7"/>',
  database: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12v7c0 1.7 3.6 3 8 3s8-1.3 8-3v-7"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  "chevron-right": '<path d="m9 6 6 6-6 6"/>',
  download: '<path d="M12 3v12m-4-4 4 4 4-4M5 16v4h14v-4"/>',
  link: '<path d="M14 4h6v6m0-6-8 8m6 1v7H4V6h7"/>',
  right: '<path d="M4 12h15m-6-6 6 6-6 6"/>',
  arrow: '<path d="M12 20V4m-5 5 5-5 5 5"/>',
  search: '<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4.5 4.5"/>',
  sort: '<path d="m9 8 3-3 3 3m-6 8 3 3 3-3"/>',
  chart: '<path d="M4 19h16M6 15l4-5 4 2 5-6"/>',
};

const pages = {
  overview: "财务概览", statements: "三大财务报表", profit: "盈利能力", solvency: "偿债能力",
  growth: "营运与成长", cash: "现金流分析", dupont: "杜邦与结构分析", insights: "结论与风险", sources: "数据与方法",
};

const colors = ["#2c5cda", "#69a3e7", "#07877f", "#8160be", "#c06b31"];
const money = "usd_millions";
const percent = "percent";
const multiple = "multiple";
const days = "days";
const numberFormats = {
  [money]: new Intl.NumberFormat("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
  [percent]: new Intl.NumberFormat("zh-CN", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 }),
  [multiple]: new Intl.NumberFormat("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
  [days]: new Intl.NumberFormat("zh-CN", { minimumFractionDigits: 1, maximumFractionDigits: 1 }),
};
const unitNames = {[money]: "亿美元", [percent]: "%", [multiple]: "倍", [days]: "天"};
const exportUnits = {[money]: "USD millions", [percent]: "ratio", [multiple]: "times", [days]: "days"};

const state = {
  year: null, range: "5", chartTab: "performance", statement: "income", query: "", formulaQuery: "",
  sort: {key: null, direction: "desc"},
};

const chartTabs = {
  performance: {name: "经营表现", title: "营业收入与净利润", ids: ["revenue", "net_income"], unit: money, type: "bar", colors: [colors[0], colors[2]]},
  cash: {name: "现金流", title: "经营现金流与自由现金流", ids: ["operating_cash_flow", "free_cash_flow"], unit: money, type: "bar", colors: [colors[0], colors[2]]},
  profit: {name: "盈利能力", title: "盈利能力趋势", ids: ["gross_margin", "operating_margin", "net_margin"], unit: percent, type: "line"},
};

const metricPages = {
  profit: {
    description: "从毛利率、营业利润率与资本回报率观察盈利变化。",
    kpis: ["gross_margin", "operating_margin", "net_margin", "roe"],
    groups: [
      {title: "利润率趋势", ids: ["gross_margin", "operating_margin", "net_margin"], unit: percent, type: "line"},
      {title: "资产与权益回报", ids: ["roa", "roe"], unit: percent, type: "line"},
    ],
    note: "ROA 与 ROE 分别采用期初、期末总资产和股东权益的平均值。利润率按同一财年营业收入计算。",
  },
  solvency: {
    description: "同时观察短期流动性、负债结构与利息偿付能力。",
    kpis: ["current_ratio", "quick_ratio", "debt_ratio", "interest_bearing_debt"],
    groups: [
      {title: "短期偿债与利息保障", ids: ["current_ratio", "quick_ratio"], unit: multiple, type: "line"},
      {title: "总负债与有息负债", ids: ["liabilities", "interest_bearing_debt"], unit: money, type: "bar", colors: [colors[0], colors[2]]},
      {title: "利息保障倍数", ids: ["interest_coverage"], unit: multiple, type: "line"},
      {title: "资产负债率", ids: ["debt_ratio"], unit: percent, type: "line"},
    ],
    note: "资产负债率使用总负债。有息负债口径及利息分母见指标说明。年度比较需结合报告中的资本租赁和承诺。",
  },
  growth: {
    description: "跟踪规模增长、资产效率、周转周期和业务分部收入。",
    kpis: ["revenue_growth", "revenue_cagr", "asset_turnover", "cash_conversion_cycle"],
    groups: [
      {title: "收入、利润与资产增速", ids: ["revenue_growth", "net_income_growth", "assets_growth"], unit: percent, type: "line"},
      {title: "周转天数与现金转换周期", ids: ["days_inventory", "days_receivable", "days_payable", "cash_conversion_cycle"], unit: days, type: "line"},
      {title: "资产周转率", ids: ["asset_turnover", "inventory_turnover", "receivable_turnover"], unit: multiple, type: "line"},
      {title: "业务分部收入", ids: ["segment_productivity_revenue", "segment_intelligent_cloud_revenue", "segment_personal_computing_revenue"], unit: money, type: "bar"},
    ],
    note: "同比在基期缺失、为零或为负时显示 N/A。微软披露过业务分部分类变更，分部比较请核对原报告口径。",
  },
  cash: {
    description: "按经营、投资和筹资活动拆解现金流，并检查利润的现金支持。",
    kpis: ["operating_cash_flow", "capital_expenditure", "free_cash_flow", "operating_cash_to_net_income"],
    groups: [
      {title: "三类活动现金流", ids: ["operating_cash_flow", "investing_cash_flow", "financing_cash_flow"], unit: money, type: "bar"},
      {title: "净利润与经营现金流", ids: ["net_income", "operating_cash_flow"], unit: money, type: "bar", colors: [colors[1], colors[2]]},
      {title: "资本开支与自由现金流", ids: ["capital_expenditure", "free_cash_flow"], unit: money, type: "bar"},
    ],
    note: "自由现金流采用经营活动现金流减现金资本性支出。金额按现金流量表披露口径展示。",
  },
  dupont: {
    description: "将净资产收益率分解为盈利、效率与财务杠杆，并查看三表结构。",
    kpis: ["net_margin", "asset_turnover", "equity_multiplier", "dupont_roe"],
    groups: [
      {title: "净利率与净资产收益率", ids: ["net_margin", "dupont_roe"], unit: percent, type: "line"},
      {title: "总资产周转率与权益乘数", ids: ["asset_turnover", "equity_multiplier"], unit: multiple, type: "line"},
      {title: "营业成本及主要费用率", ids: ["cost_ratio", "rd_ratio", "sales_ratio", "admin_ratio"], unit: percent, type: "line"},
      {title: "资产结构与股东权益占比", ids: ["current_asset_share", "ppe_share", "equity_ratio"], unit: percent, type: "line"},
    ],
    note: "杜邦三因素分解以净利率 × 总资产周转率 × 权益乘数计算 ROE。资产与权益均采用期初、期末平均值。",
  },
};

const statementNames = {income: "利润表", balance: "资产负债表", cash: "现金流量表", segments: "分部收入"};
const statementSynonyms = {cashflow: "cash", segment: "segments"};
const categoryNames = {overview: "经营概况", profit: "盈利能力", solvency: "偿债能力", efficiency: "营运效率", growth: "成长能力", cash: "现金及现金流", dupont: "杜邦分析", structure: "财务结构", income: "利润表", balance: "资产负债表", cashflow: "现金流量表", segment: "分部收入", segments: "分部收入"};

const root = document.querySelector("#page-root");
const nav = document.querySelector("#main-nav");
const sidebar = document.querySelector("#sidebar");
const menu = document.querySelector("#mobile-menu");
const overlay = document.querySelector("#sidebar-overlay");
const liveStatus = document.querySelector("#live-status");
let data;
let chartDisposers = [];

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
}
const e = escapeHtml;

function safeUrl(value) {
  if (typeof value !== "string" || !value) return null;
  try {
    const url = new URL(value);
    return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
  } catch { return null; }
}

function icon(name) {
  return `<span data-icon="${e(name)}" aria-hidden="true">${svgIcon(name)}</span>`;
}
function svgIcon(name) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name] || ""}</svg>`;
}

document.querySelectorAll("[data-icon]").forEach((node) => { node.innerHTML = svgIcon(node.dataset.icon); });

function formatValue(value, unit, showUnit = true) {
  if (!Number.isFinite(value)) return "N/A";
  const amount = unit === money ? value / 100 : value;
  const numerals = numberFormats[unit]?.format(amount) ?? Number(value.toPrecision(5)).toLocaleString("zh-CN");
  if (unit === percent || !showUnit || !unitNames[unit]) return numerals;
  return `${numerals}${unit === multiple ? "" : " "}${unitNames[unit]}`;
}

function metric(key) {
  return data.catalog[key] || {zh: key, en: key, unit: money};
}

function readValue(key, year = state.year) {
  const stored = data.series[key];
  if (Array.isArray(stored)) return stored[data.years.indexOf(year)] ?? null;
  return stored?.[year] ?? null;
}

function selectedYears() {
  if (state.range === "all") return data.years;
  return data.years.filter((year) => year <= state.year).slice(-Number(state.range));
}
function spanLabel(years = selectedYears()) {
  if (!years.length) return "无年度";
  const first = years[0];
  const last = years.at(-1);
  return first === last ? `FY${first}` : `FY${first}–FY${last}`;
}
function route() {
  const [routeKey, query = ""] = location.hash.slice(1).split("?");
  const params = new URLSearchParams(query);
  return {
    id: Object.hasOwn(pages, routeKey) ? routeKey : "overview",
    metricId: params.get("metric"),
    section: params.get("section"),
  };
}
function formulaLink(key, content = "计算口径") {
  return `<a href="#sources?metric=${encodeURIComponent(key)}">${e(content)}</a>`;
}

function controls() {
  return `<div class="controls">
    <label class="control" for="year-select">财年
      <select id="year-select">${[...data.years].reverse().map((year) => `<option value="${year}" ${year === state.year ? "selected" : ""}>FY ${year}</option>`).join("")}</select>
    </label>
    <label class="control" for="range-select">时间范围
      <select id="range-select">${[["3", "近 3 年"], ["5", "近 5 年"], ["all", "全部年度"]].map(([value, label]) => `<option value="${value}" ${value === state.range ? "selected" : ""}>${label}</option>`).join("")}</select>
    </label>
    <button type="button" class="button button-primary" id="export-csv">${icon("download")}导出 CSV</button>
  </div>`;
}

function pageHeading(title, description, withControls = true) {
  return `<div class="page-heading"><div><h1>${e(title)}</h1><p class="page-description">${e(description)}</p></div>${withControls ? controls() : ""}</div>`;
}

function makeKpi(key, opts = {}) {
  const item = metric(key);
  const value = readValue(key);
  const formatted = formatValue(value, item.unit, false);
  const previous = readValue(key, state.year - 1);
  const color = opts.color || (opts.variant === "teal" ? colors[2] : colors[0]);
  const periodValues = selectedYears().map((year) => readValue(key, year));
  const spark = drawSparkline(periodValues, color);
  let foot = `<span>${opts.foot ? e(opts.foot) : formulaLink(key)}</span>`;
  if (opts.delta && Number.isFinite(value)) {
    const growth = opts.delta === "points"
      ? Number.isFinite(previous) ? (value - previous) * 100 : null
      : opts.growthKey ? readValue(opts.growthKey)
        : Number.isFinite(previous) && previous > 0 ? (value / previous - 1) * 100 : null;
    if (Number.isFinite(growth)) {
      const delta = opts.growthKey ? growth * 100 : growth;
      const direction = delta < 0 ? "down" : delta > 0 ? "up" : "";
      foot = `<span class="kpi-trend ${direction}">${direction ? icon("arrow") : ""}${delta > 0 ? "+" : ""}${delta.toFixed(1)}${opts.delta === "points" ? " 个百分点" : "%"}</span><span>同比</span>`;
    }
  }
  return `<article class="kpi-card" data-metric="${e(key)}">
    <div class="kpi-top"><span>${e(opts.label || item.zh)}</span><span class="kpi-icon ${e(opts.variant || "")}" data-icon="${e(opts.icon || "chart")}" aria-hidden="true">${svgIcon(opts.icon || "chart")}</span></div>
    <div class="kpi-value" title="${e(item.en)}"><strong>${e(formatted)}</strong>${Number.isFinite(value) && item.unit !== percent && unitNames[item.unit] ? `<small>${unitNames[item.unit]}</small>` : ""}</div>
    <div class="kpi-foot">${foot}${spark}</div>
  </article>`;
}

function overview() {
  const company = data.company;
  const latest = data.years.at(-1);
  const tab = chartTabs[state.chartTab];
  const profitKey = "revenue_growth";
  return `<section class="company-heading">
    <div class="company-detail">
      <span class="company-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
      <div><div class="company-name"><h1>${e(company.name || "微软公司")}</h1><span class="company-symbol">${e(company.ticker || "MSFT")}</span></div>
      <p class="company-meta">${e(company.name_en || "Microsoft Corporation")}<span class="company-extra">${e(company.exchange || "NASDAQ")}</span>${company.industry ? `<span class="company-extra">${e(company.industry)}</span>` : ""}</p></div>
    </div>${controls()}
  </section>
  <section aria-labelledby="overview-kpis">
    <div class="section-titlebar"><h2 id="overview-kpis">核心财务指标</h2><span class="section-context">FY${state.year} 财年 · 金额以美元计</span></div>
    <div class="kpi-grid">
      ${makeKpi("revenue", {label: "营业收入", icon: "profit", delta: "relative", growthKey: profitKey})}
      ${makeKpi("net_income", {label: "净利润", icon: "growth", delta: "relative", growthKey: "net_income_growth", variant: "teal"})}
      ${makeKpi("operating_cash_flow", {label: "经营活动现金流", icon: "cash", delta: "relative", variant: "ink"})}
      ${makeKpi("roe", {label: "净资产收益率", icon: "layers", delta: "points", variant: "teal"})}
    </div>
  </section>
  <div class="dashboard-grid">
    <section class="panel chart-panel" aria-labelledby="overview-chart-title">
      <div class="panel-header">
        <div><h2 id="overview-chart-title">${e(tab.title)}</h2><p>${spanLabel()} 财年</p></div>
        <div class="tabs compact" role="group" aria-label="经营趋势指标">
          ${Object.entries(chartTabs).map(([key, value]) => `<button type="button" class="tab-button" data-chart-tab="${key}" aria-pressed="${key === state.chartTab}">${e(value.name)}</button>`).join("")}
        </div>
      </div>
      <div class="chart" id="overview-chart"></div>
    </section>
    ${overviewInsights()}
  </div>
  <section class="panel dashboard-bottom" aria-labelledby="snapshot-title">
    <div class="panel-header"><div><h2 id="snapshot-title">财务快照</h2><p>FY${state.year} 期末余额及全年现金流</p></div><a class="text-link" href="#statements">查看财务报表 ${icon("right")}</a></div>
    <div class="summary-strip">${["assets", "liabilities", "equity", "free_cash_flow"].map((key) => `<div><span>${e(metric(key).zh)}</span><b>${e(formatValue(readValue(key), money))}</b></div>`).join("")}</div>
  </section>
  <div class="page-footer"><span>微软年度报告 · 截至 FY${latest} · ${spanLabel(data.years)} 已收录 · 财年截止日 6 月 30 日</span><a href="#sources?section=original-data">数据来源与指标口径</a></div>`;
}

function observation(title, text) {
  return `<li><span class="insight-dot" aria-hidden="true"></span><div><h3>${e(title)}</h3><p>${e(text)}</p></div></li>`;
}

function overviewInsights() {
  const selected = state.year;
  const value = (id) => formatValue(readValue(id), metric(id).unit);
  const ratio = readValue("operating_cash_to_net_income");
  const profit = `当年毛利率为 ${value("gross_margin")}，营业利润率为 ${value("operating_margin")}，净利率为 ${value("net_margin")}。`;
  const cash = `经营现金流为 ${value("operating_cash_flow")}${Number.isFinite(ratio) ? `，相当于净利润的 ${formatValue(ratio, multiple)}` : ""}。`;
  const capex = `现金资本开支为 ${value("capital_expenditure")}，按同口径计算的自由现金流为 ${value("free_cash_flow")}。`;
  return `<section class="panel insight-panel" aria-labelledby="observations-title">
    <div class="panel-header"><div><h2 id="observations-title">关键观察</h2><p>FY${selected} 财年数据解读</p></div></div>
    <ul class="insight-list">${observation("利润率结构", profit)}${observation("利润的现金支持", cash)}${observation("资本开支与自由现金流", capex)}</ul>
    <a class="text-link" href="#insights">查看结论与风险 ${icon("right")}</a>
  </section>`;
}

function dupontEquation() {
  const parts = ["net_margin", "asset_turnover", "equity_multiplier", "dupont_roe"];
  const labels = ["销售净利率", "总资产周转率", "权益乘数", "杜邦 ROE"];
  return `<section class="panel equation-panel" aria-labelledby="equation-title">
    <div class="panel-header"><div><h2 id="equation-title">杜邦三因素分解</h2><p>FY${state.year} 财年 · 按完整精度计算</p></div></div>
    <div class="equation">${parts.map((key, index) => `${index ? `<span class="equation-operator" aria-label="${index === parts.length - 1 ? "等于" : "乘以"}">${index === parts.length - 1 ? "=" : "×"}</span>` : ""}
      <div class="equation-part ${index === parts.length - 1 ? "equation-result" : ""}">
        <span>${formulaLink(key, labels[index])}</span><strong>${e(formatValue(readValue(key), metric(key).unit))}</strong>
      </div>`).join("")}</div>
  </section>`;
}

function showMetricPage(id) {
  const spec = metricPages[id];
  const metricIds = new Set([...spec.kpis, ...spec.groups.flatMap((group) => group.ids)]);
  if (id === "growth") {
    ["segment_productivity_growth", "segment_cloud_growth", "segment_personal_growth"].forEach((key) => metricIds.add(key));
  }
  if (id === "cash") {
    ["operating_cash_margin", "free_cash_flow_margin"].forEach((key) => metricIds.add(key));
  }
  if (id === "dupont") {
    Object.keys(data.catalog).filter((key) => metric(key).category === "structure").forEach((key) => metricIds.add(key));
  }
  const activeMetrics = [...metricIds].filter((key) => Object.hasOwn(data.catalog, key));

  return `<div class="metric-page">
    ${pageHeading(pages[id], spec.description)}
    ${id === "dupont" ? dupontEquation() : `<div class="section-titlebar"><h2>核心指标</h2><span class="section-context">FY${state.year} 财年</span></div>
      <div class="kpi-grid">${spec.kpis.map((key, i) => makeKpi(key, {variant: i % 2 ? "teal" : "", icon: i % 2 ? "growth" : "chart"})).join("")}</div>`}
    <div class="metric-grid">
      ${spec.groups.map((group, index) => `<section class="panel">
        <div class="panel-header"><div><h2>${e(group.title)}</h2><p>${spanLabel()} 财年</p></div></div>
        <div class="chart" id="module-chart-${index}"></div>
      </section>`).join("")}
    </div>
    <div class="context-note" role="note">${e(spec.note)}</div>
    <section class="panel data-panel metric-detail">
      <div class="panel-header"><div><h2>${id === "dupont" ? "杜邦分解与纵向结构" : "历年指标明细"}</h2><p>所选范围 ${spanLabel()} · 每项指标可查看计算口径</p></div></div>
      ${metricTable(activeMetrics)}
    </section>
  </div>`;
}

function metricTable(keys) {
  const years = [...selectedYears()].reverse();
  return `<div class="table-scroll" tabindex="0" role="region" aria-label="历年财务指标表">
    <table class="data-table"><thead><tr><th scope="col" class="row-label">财务指标</th>${years.map((year) => `<th scope="col" data-current="${state.year === year}">FY${year}</th>`).join("")}<th scope="col">口径</th></tr></thead>
    <tbody>${keys.map((key) => {
      const item = metric(key);
      return `<tr><th scope="row" class="row-label">${e(item.zh)}<small>${e(item.en)}</small></th>
        ${years.map((year) => cellValue(key, year, item.unit)).join("")}
        <td class="method-link">${formulaLink(key)}</td></tr>`;
    }).join("")}</tbody></table>
  </div>`;
}

function normalizeStatement(value) { return statementSynonyms[value] || value; }
function allStatementRows() {
  return data.rows.filter((row) => normalizeStatement(row.statement) === state.statement);
}

function statementRows() {
  const rows = allStatementRows();
  const available = new Set(rows.map((row) => row.key));
  const query = state.query.trim().toLocaleLowerCase();
  const keys = Object.keys(data.catalog).filter((key) => available.has(key)
    && [key, metric(key).zh, metric(key).en].some((name) => String(name).toLocaleLowerCase().includes(query)));
  const sort = state.sort;
  const direction = sort.direction === "asc" ? 1 : -1;
  if (sort.key === "label") {
    keys.sort((a, b) => direction * metric(a).zh.localeCompare(metric(b).zh, "zh-CN"));
  } else if (sort.key) {
    keys.sort((a, b) => {
      const first = readValue(a, sort.key);
      const next = readValue(b, sort.key);
      if (!Number.isFinite(first)) return Number.isFinite(next) ? 1 : 0;
      if (!Number.isFinite(next)) return -1;
      return direction * (first - next);
    });
  }
  return keys;
}

function rowSource(row) {
  const sourceURL = safeUrl(row?.source_url);
  return sourceURL || safeUrl(data.sources.find((source) => source.id === row?.source_id)?.url);
}

function missingReason(key, year) {
  return data.missing?.[key]?.[year] || "所需数据缺失或该指标在本财年不适用。";
}

function cellValue(key, year, unit, provenance) {
  const value = readValue(key, year);
  const props = `data-current="${year === state.year}"`;
  if (!Number.isFinite(value)) {
    const reason = missingReason(key, year);
    return `<td ${props} class="empty-cell"><span title="${e(reason)}" aria-label="N/A，${e(reason)}">N/A</span></td>`;
  }
  const url = rowSource(provenance);
  const title = [provenance?.source_location, provenance?.notes].filter(Boolean).join(" · ");
  const text = e(formatValue(value, unit));
  const display = url ? `<a href="${e(url)}" target="_blank" rel="noopener noreferrer" title="${e(title)}" aria-label="${text}，查阅 FY${year} 年报来源">${text}</a>` : text;
  return `<td ${props}>${display}</td>`;
}

function sortHeader(key, label, isRowLabel = false) {
  const active = state.sort.key === key;
  const aria = active ? ` aria-sort="${state.sort.direction === "asc" ? "ascending" : "descending"}"` : "";
  return `<th scope="col"${isRowLabel ? ' class="row-label"' : ""} ${aria} data-current="${key === state.year}">
    <button type="button" data-sort="${e(key)}">${e(label)}${icon(active ? "arrow" : "sort")}</button>
  </th>`;
}

function statementTable() {
  const keys = statementRows();
  const years = [...selectedYears()].reverse();
  const raw = new Map(allStatementRows().map((row) => [`${row.key}:${row.year}`, row]));
  return `<div class="table-scroll" tabindex="0" role="region" aria-label="${statementNames[state.statement]}数据表">
    <table class="data-table">
      <thead><tr>${sortHeader("label", "财务科目", true)}${years.map((year) => sortHeader(year, `FY${year}`)).join("")}<th scope="col">FY${state.year} 溯源</th></tr></thead>
      <tbody>${keys.length ? keys.map((key) => {
        const item = metric(key);
        const record = raw.get(`${key}:${state.year}`);
        return `<tr>
          <th scope="row" class="row-label">${formulaLink(key, item.zh)}<small>${e(item.en)}</small></th>
          ${years.map((year) => cellValue(key, year, item.unit, raw.get(`${key}:${year}`))).join("")}
          <td>${record ? `<button type="button" class="button table-source-button" data-provenance="${e(key)}">来源</button>` : "N/A"}</td></tr>`;
      }).join("") : `<tr><td class="empty-row" colspan="${years.length + 2}">没有找到匹配的财务科目。</td></tr>`}</tbody>
    </table>
  </div>`;
}

function searchControl(id, value, label, placeholder) {
  return `<label class="search-input" for="${e(id)}">${icon("search")}<span class="visually-hidden">${e(label)}</span><input type="search" id="${e(id)}" value="${e(value)}" placeholder="${e(placeholder)}" autocomplete="off"></label>`;
}

function statements() {
  return `${pageHeading(pages.statements, "查询年度合并财务报表和分部披露，点击金额可查阅对应年报。")}
  <section class="panel data-panel" aria-label="财务报表查询">
    <div class="tabs table-tabs" role="group" aria-label="报表类别">
      ${Object.entries(statementNames).map(([key, name]) => `<button type="button" class="tab-button" data-statement="${key}" aria-pressed="${key === state.statement}">${name}</button>`).join("")}
    </div>
    <div class="table-toolbar">
      ${searchControl("statement-search", state.query, "搜索科目", "搜索科目或英文名称")}
      <span class="table-meta" id="statement-count" aria-live="polite">${statementRows().length} 个科目 · ${spanLabel()} · 亿美元</span>
    </div>
    <div id="statement-table">${statementTable()}</div>
    <dialog id="provenance-dialog" aria-labelledby="provenance-heading"></dialog>
  </section>
  <div class="page-footer"><span>导出包含当前报表、时间范围和搜索结果，金额单位为百万美元。</span><a href="#sources">查看数据治理说明</a></div>`;
}

function openProvenance(key) {
  const row = allStatementRows().find((item) => item.key === key && item.year === state.year);
  const dialog = document.querySelector("#provenance-dialog");
  if (!row || !dialog) return;
  const definition = metric(key);
  const source = data.sources.find((item) => item.id === row.source_id);
  const url = rowSource(row);
  dialog.innerHTML = `<form method="dialog" class="dialog-content">
    <div class="panel-header"><div><h2 id="provenance-heading">${e(definition.zh)}</h2><p>FY${row.year} · ${e(definition.en)}</p></div><button type="submit" class="button">关闭</button></div>
    <dl class="definition-grid">
      <dt>报表值</dt><dd>${e(formatValue(row.value, money))}</dd>
      <dt>报告</dt><dd>${e(source?.name || row.source_id)}</dd>
      <dt>定位</dt><dd>${e(row.source_location)}</dd>
      <dt>财务期间</dt><dd>${e([row.period_start, row.period_end].filter(Boolean).join(" 至 "))}</dd>
      <dt>原始单位</dt><dd>${e(row.source_unit)}</dd>
      <dt>获取日期</dt><dd>${e(source?.retrieved_on || "—")}</dd>
      <dt>口径说明</dt><dd>${e(row.notes || "按年度报告披露列提取。")}</dd>
    </dl>
    ${url ? `<a class="text-link" href="${e(url)}" target="_blank" rel="noopener noreferrer">打开原始年报 ${icon("link")}</a>` : ""}
  </form>`;
  dialog.showModal();
}

function updateStatementTable() {
  const count = document.querySelector("#statement-count");
  count.textContent = `${statementRows().length} 个科目 · ${spanLabel()} · 亿美元`;
  document.querySelector("#statement-table").innerHTML = statementTable();
}

function externalLinks(links) {
  return (links || []).map((link) => {
    const url = safeUrl(link.url || link.href);
    return url ? `<a class="text-link" href="${e(url)}" target="_blank" rel="noopener noreferrer">${e(link.label || link.name || "原始披露")} ${icon("link")}</a>` : "";
  }).join("");
}

function insights() {
  const research = window.FINANCIAL_INSIGHTS;
  const items = research?.items || [];
  const report = `<a class="button" href="./docs/analysis.html">${icon("note")}阅读完整分析报告</a>`;
  return `${pageHeading(pages.insights, "结合财务数据、年度报告和管理层讨论解读经营变化。", false)}
    <section class="panel data-panel">
      <div class="panel-header"><div><h2>综合结论</h2><p>观察截至 ${e(research?.asOf ? typeof research.asOf === "number" ? `FY${research.asOf}` : research.asOf : spanLabel(data.years))}</p></div>${report}</div>
      <p class="panel-description">${e(research?.summary || "分项结论与年度报告引证见完整分析报告。")}</p>
    </section>
    ${items.map((item) => `
      <article class="panel insight-detail">
        <span class="analysis-label">${e(item.category)}</span>
        <h2>${e(item.title)}</h2>
        <dl>
          ${[["数据事实", item.finding], ["公司披露", item.disclosure], ["分析判断", item.interpretation], ["待确认因素", item.uncertainty]]
            .filter(([, value]) => value).map(([label, value]) => `<dt>${label}</dt><dd>${e(value)}</dd>`).join("")}
        </dl>
        <div class="link-group">${externalLinks(item.sources)}</div>
      </article>
    `).join("")}`;
}

function definitionList(chosen) {
  const query = state.formulaQuery.trim().toLocaleLowerCase();
  const cards = Object.entries(data.catalog).filter(([key, item]) => {
    return [key, item.zh, item.en, item.category, categoryNames[item.category]].some((value) => String(value).toLocaleLowerCase().includes(query));
  }).map(([key, item]) => {
    const records = Array.isArray(item.sources) ? item.sources : [];
    const sourceLinks = records.map((sourceKey) => {
      const recent = [...data.rows].reverse().find((row) => row.key === sourceKey && row.year <= state.year);
      const url = rowSource(recent);
      return url ? `<a href="${e(url)}" target="_blank" rel="noopener noreferrer" title="${e(recent.source_location)}">${e(metric(sourceKey).zh)}</a>` : e(metric(sourceKey).zh);
    });
    return `<details class="definition" id="definition-${e(key)}" ${chosen === key ? "open" : ""}>
      <summary>${e(item.zh)} <small>${e(item.en)}</small></summary>
      <dl class="definition-grid">
        <dt>类别</dt><dd>${e(item.statement_name || categoryNames[item.category] || item.category)}</dd>
        <dt>公式</dt><dd>${e(item.formula)}</dd>
        <dt>用途</dt><dd>${e(item.description)}</dd>
        <dt>局限</dt><dd>${e(item.limitations)}</dd>
        <dt>单位</dt><dd>${e(item.unit === money ? "界面为亿美元，CSV 为百万美元" : unitNames[item.unit])}</dd>
        <dt>来源科目</dt><dd>${sourceLinks.join("、") || "见数据字典与年报"}</dd>
        ${data.missing?.[key]?.[state.year] ? `<dt>FY${state.year}</dt><dd>${e(missingReason(key, state.year))}</dd>` : ""}
      </dl>
    </details>`;
  });
  return cards.join("") || '<p class="detail-empty" role="status">没有匹配的指标定义。</p>';
}

function sources(chosen) {
  const summary = data.quality?.summary;
  const checkLabels = {pass: "通过", fail: "异常", na: "未验证"};
  const checkSummary = summary ? `<p class="panel-description">${Object.entries(checkLabels).map(([key, label]) => `${label} ${Number(summary[key] || 0)} 项`).join(" · ")}</p>` : "";
  const exceptions = data.quality?.checks?.filter((check) => check.status !== "pass") || [];
  return `${pageHeading(pages.sources, "查阅原始报告、财务指标公式与数据质量检查。", false)}
  <section class="panel data-panel" id="formula-panel" aria-labelledby="formula-heading">
    <div class="panel-header"><div><h2 id="formula-heading">指标公式与科目说明</h2><p>展开任一条目查看公式、用途、局限和来源科目。</p></div></div>
    <div class="table-toolbar">${searchControl("formula-search", state.formulaQuery, "搜索指标与公式", "搜索指标名称或英文")}</div>
    <div id="formula-list">${definitionList(chosen)}</div>
  </section>
  <section class="panel data-panel" id="data-quality" aria-labelledby="quality-heading" tabindex="-1">
    <div class="panel-header"><div><h2 id="quality-heading">数据质量复核</h2>${checkSummary}</div><a class="text-link" href="./docs/acceptance.md">查看验收记录 ${icon("right")}</a></div>
    <p class="panel-description">核对三大报表关键勾稽、杜邦恒等式和原始披露。无法独立复核的记录保留缺失状态和检查说明。</p>
    <ul class="checks-list">${exceptions.map((check) => `<li>FY${e(check.year)} · ${e(check.check)} · ${e(checkLabels[check.status] || check.status)}</li>`).join("")}</ul>
  </section>
  <section class="panel data-panel" id="original-data" aria-labelledby="sources-heading" tabindex="-1">
    <div class="panel-header"><div><h2 id="sources-heading">原始数据与年度报告</h2><p>${spanLabel(data.years)} 财年${data.baseline_year ? ` · FY${e(data.baseline_year)} 用于计算首个展示财年的年初平均值及同比` : ""}</p></div><a class="text-link" href="./docs/DATA.md">数据字典与处理流程 ${icon("right")}</a></div>
    <div class="table-scroll" tabindex="0" role="region" aria-label="原始报告来源表">
      <table class="data-table"><thead><tr><th scope="col" class="row-label">官方来源</th><th scope="col">报告财年</th><th scope="col">获取日期</th></tr></thead>
      <tbody>${data.sources.map((source) => `<tr><th scope="row" class="row-label">${externalLinks([source]) || e(source.name)}</th>
        <td>${source.report_year ? `FY${e(source.report_year)}` : "—"}</td><td>${e(source.retrieved_on || "—")}</td></tr>`).join("")}</tbody></table>
    </div>
  </section>`;
}

function attachChart(group, selector) {
  const series = group.ids.filter((key) => Object.hasOwn(data.catalog, key)).map((id, i) => ({
    label: metric(id).zh,
    color: group.colors?.[i] || colors[i % colors.length],
    values: selectedYears().map((year) => readValue(id, year)),
  }));
  const node = document.querySelector(selector);
  if (!node) return;
  chartDisposers.push(renderChart(node, {
    label: group.title,
    years: selectedYears(),
    selectedYear: state.year,
    series,
    type: group.type,
    unit: group.unit,
    formatValue,
  }));
}

function render({focus = "", top = false} = {}) {
  const {id, metricId, section} = route();
  chartDisposers.forEach((dispose) => dispose());
  chartDisposers = [];
  for (const link of nav.querySelectorAll("[data-nav]")) {
    if (link.dataset.nav === id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  document.querySelector("#breadcrumb-current").textContent = pages[id];
  document.title = `${pages[id]} · ${data.company.name} · 上市公司财务分析`;
  if (id === "overview") {
    root.innerHTML = overview();
    attachChart(chartTabs[state.chartTab], "#overview-chart");
  } else if (id === "statements") {
    root.innerHTML = statements();
  } else if (Object.hasOwn(metricPages, id)) {
    root.innerHTML = showMetricPage(id);
    metricPages[id].groups.forEach((group, i) => attachChart(group, `#module-chart-${i}`));
  } else if (id === "insights") {
    root.innerHTML = insights();
  } else {
    root.innerHTML = sources(metricId);
  }
  root.setAttribute("aria-busy", "false");
  if (top) window.scrollTo(0, 0);
  if (focus) document.querySelector(focus)?.focus({preventScroll: true});
  if (id === "sources" && metricId && Object.hasOwn(data.catalog, metricId)) {
    const definition = document.getElementById(`definition-${metricId}`);
    definition?.scrollIntoView({block: "nearest"});
    definition?.querySelector("summary")?.focus({preventScroll: true});
  } else if (id === "sources" && ["original-data", "data-quality"].includes(section)) {
    const target = document.getElementById(section);
    target?.scrollIntoView({block: "start"});
    target?.focus({preventScroll: true});
  }
}

function csvCell(value) {
  const text = String(value ?? "");
  return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function exportCsv() {
  const {id} = route();
  let headers = ["财年", "指标代码", "中文名", "英文名", "数值", "单位", "缺失原因"];
  let output = [];
  const years = selectedYears();
  if (id === "statements") {
    headers = [...headers, "原始来源", "来源定位", "原始披露单位", "处理说明"];
    const raw = new Map(allStatementRows().map((row) => [`${row.key}:${row.year}`, row]));
    for (const key of statementRows()) {
      const item = metric(key);
      for (const year of years) {
        const record = raw.get(`${key}:${year}`);
        const value = readValue(key, year);
        output.push([year, key, item.zh, item.en, value ?? "N/A", exportUnits[item.unit], value == null ? missingReason(key, year) : "", rowSource(record), record?.source_location, record?.source_unit, record?.notes]);
      }
    }
  } else {
    const metricIds = id === "overview" ? Object.keys(data.catalog) : [...new Set([
      ...metricPages[id].kpis, ...metricPages[id].groups.flatMap((group) => group.ids),
      ...[...root.querySelectorAll(".method-link a")].map((link) => new URLSearchParams(link.hash.split("?")[1]).get("metric")),
    ])];
    output = metricIds.filter((key) => Object.hasOwn(data.catalog, key)).flatMap((key) => {
      const item = metric(key);
      return years.map((year) => {
        const value = readValue(key, year);
        return [year, key, item.zh, item.en, value ?? "N/A", exportUnits[item.unit], value == null ? missingReason(key, year) : ""];
      });
    });
  }
  const content = [headers, ...output].map((row) => row.map(csvCell).join(",")).join("\r\n");
  const blob = new Blob(["\ufeff", content, "\r\n"], {type: "text/csv;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const download = document.createElement("a");
  download.href = url;
  download.download = `MSFT-${id === "statements" ? state.statement : id}-FY${years[0]}-FY${years.at(-1)}.csv`;
  document.body.append(download);
  download.click();
  download.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  liveStatus.textContent = `已导出 ${output.length} 行数据。`;
}

function openMenu(open) {
  sidebar.dataset.open = String(open);
  menu.setAttribute("aria-expanded", String(open));
  menu.setAttribute("aria-label", open ? "关闭导航" : "打开导航");
  overlay.hidden = !open;
}

menu.addEventListener("click", () => {
  const next = sidebar.dataset.open !== "true";
  openMenu(next);
  if (next) nav.querySelector('[aria-current="page"]')?.focus();
});
overlay.addEventListener("click", () => { openMenu(false); menu.focus(); });
nav.addEventListener("click", () => openMenu(false));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && sidebar.dataset.open === "true") {
    openMenu(false);
    menu.focus();
  }
});
document.querySelector(".skip-link").addEventListener("click", (event) => { event.preventDefault(); root.focus(); });

root.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button || !data) return;
  if (button.id === "export-csv") {
    exportCsv();
  } else if (button.dataset.chartTab) {
    state.chartTab = button.dataset.chartTab;
    render({focus: `[data-chart-tab="${state.chartTab}"]`});
  } else if (button.dataset.statement) {
    state.statement = button.dataset.statement;
    state.sort = {key: null, direction: "desc"};
    render({focus: `[data-statement="${state.statement}"]`});
  } else if (button.dataset.sort) {
    const key = button.dataset.sort === "label" ? "label" : Number(button.dataset.sort);
    state.sort = {key, direction: state.sort.key === key && state.sort.direction === "desc" ? "asc" : "desc"};
    updateStatementTable();
    root.querySelector(`[data-sort="${key}"]`)?.focus({preventScroll: true});
  } else if (button.dataset.provenance) {
    openProvenance(button.dataset.provenance);
  }
});

root.addEventListener("change", (event) => {
  const id = event.target.id;
  if (id === "year-select") state.year = Number(event.target.value);
  else if (id === "range-select") state.range = event.target.value;
  else return;
  render({focus: `#${id}`});
});

root.addEventListener("input", (event) => {
  if (event.target.id === "statement-search") {
    state.query = event.target.value;
    updateStatementTable();
  } else if (event.target.id === "formula-search") {
    state.formulaQuery = event.target.value;
    document.querySelector("#formula-list").innerHTML = definitionList(null);
  }
});

window.addEventListener("hashchange", () => {
  if (!data) return;
  const selected = route();
  if (selected.metricId) state.formulaQuery = "";
  render({top: true});
});

async function start() {
  try {
    const response = await fetch("./public/data/dashboard.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    data = await response.json();
    if (!data.years?.length || !data.catalog || !data.series || !Array.isArray(data.rows) || !Array.isArray(data.sources)) {
      throw new Error("财务数据缺少必要字段");
    }
    state.year = data.years.at(-1);
    document.querySelector("#sidebar-years").textContent = `${spanLabel(data.years)} 财年`;
    render();
  } catch (error) {
    root.setAttribute("aria-busy", "false");
    root.innerHTML = '<div class="system-state"><h1>财务数据暂时无法加载</h1><p>请通过项目的 HTTP 服务访问并确认财务数据文件可读取。</p></div>';
    console.error(error);
  }
}
start();
