const svgNamespace = "http://www.w3.org/2000/svg";

const createSvg = (name, attrs = {}) => {
  const element = document.createElementNS(svgNamespace, name);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  return element;
};

const textSvg = (text, attrs) => {
  const node = createSvg("text", attrs);
  node.textContent = text;
  return node;
};

const formatTick = (value, unit) => {
  if (unit === "percent") return `${Number((value * 100).toPrecision(5))}%`;
  if (unit === "usd_millions") return Number((value / 100).toPrecision(5)).toLocaleString("zh-CN");
  if (unit === "multiple") return `${Number(value.toPrecision(5))}×`;
  return Number(value.toPrecision(5)).toLocaleString("zh-CN");
};

const niceStep = (range) => {
  const raw = range / 4 || 1;
  const power = 10 ** Math.floor(Math.log10(raw));
  const factor = [1, 2, 2.5, 5, 10].find((n) => n >= raw / power) ?? 10;
  return factor * power;
};

function drawSparkline(values, color) {
  const available = values.filter(Number.isFinite);
  if (available.length < 2) return "";
  const low = Math.min(...available);
  const high = Math.max(...available);
  const range = high - low || Math.max(Math.abs(low), 1);
  const points = values.map((value, i) => Number.isFinite(value)
    ? [2 + i * 67 / (values.length - 1), 26 - 22 * (value - low) / range]
    : null);
  const path = points.map((point, i) => point
    ? `${points[i - 1] ? "L" : "M"}${point.map((n) => n.toFixed(1)).join(",")}`
    : "").join(" ");
  return `<svg class="sparkline" viewBox="0 0 72 30" aria-hidden="true"><path d="${path}" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}

function renderChart(container, {label, years, selectedYear, series, type = "bar", unit, formatValue}) {
  const active = new Set(series.map((_, i) => i));
  const graph = document.createElement("div");
  graph.className = "chart-graph";
  const figureLabel = document.createElement("div");
  figureLabel.className = "chart-unit";
  figureLabel.textContent = {usd_millions: "单位：亿美元", percent: "单位：%", multiple: "单位：倍", days: "单位：天"}[unit] || "";

  const svg = createSvg("svg", {role: "group", "aria-label": label});
  svg.classList.add("chart-svg");
  const tooltip = document.createElement("div");
  tooltip.className = "chart-tooltip";
  tooltip.setAttribute("role", "tooltip");
  tooltip.hidden = true;
  graph.append(figureLabel, svg, tooltip);

  const legend = document.createElement("div");
  legend.className = "chart-legend";
  const buttons = series.map((item, i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "legend-button";
    button.setAttribute("aria-pressed", "true");
    const marker = document.createElement("span");
    marker.className = "legend-marker";
    marker.style.backgroundColor = item.color;
    const line = item.type === "line" || type === "line";
    if (line) marker.classList.add("legend-line");
    button.append(marker, document.createTextNode(item.label));
    button.addEventListener("click", () => {
      if (active.has(i) && active.size === 1) return;
      if (active.has(i)) active.delete(i);
      else active.add(i);
      button.setAttribute("aria-pressed", String(active.has(i)));
      buttons.forEach((other, index) => other.setAttribute("aria-disabled", String(active.size === 1 && active.has(index))));
      draw();
    });
    legend.append(button);
    return button;
  });
  if (buttons.length === 1) buttons[0].setAttribute("aria-disabled", "true");
  container.replaceChildren(graph, legend);

  function draw() {
    const width = Math.max(260, Math.round(graph.clientWidth));
    const height = width < 460 ? 235 : 292;
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.replaceChildren();
    tooltip.hidden = true;
    const shown = series.filter((_, i) => active.has(i));
    const values = shown.flatMap((item) => item.values.filter(Number.isFinite));
    if (!values.length || !years.length) {
      svg.append(textSvg("所选范围内没有可绘制的数据", {x: width / 2, y: height / 2, "text-anchor": "middle", class: "axis-label"}));
      return;
    }
    const left = unit === "usd_millions" ? 51 : 43;
    const right = width - 10;
    const top = 12;
    const bottom = height - 32;
    const step = niceStep(Math.max(0, ...values) - Math.min(0, ...values));
    const low = Math.floor(Math.min(0, ...values) / step + 1e-10) * step;
    const high = (Math.ceil(Math.max(0, ...values) / step - 1e-10) * step) || step;
    const y = (value) => bottom - (value - low) / (high - low) * (bottom - top);
    const groupWidth = (right - left) / years.length;
    const center = (index) => left + groupWidth * (index + 0.5);
    const current = years.indexOf(selectedYear);

    if (current !== -1) {
      const band = Math.min(76, groupWidth * 0.86);
      svg.append(createSvg("rect", {x: center(current) - band / 2, y: top, width: band, height: bottom - top, rx: 5, class: "chart-selection"}));
    }
    for (let i = 0; i <= Math.round((high - low) / step); i += 1) {
      const tick = low + i * step;
      const clean = Math.abs(tick) < step * 1e-7 ? 0 : tick;
      const coordinate = y(clean);
      svg.append(createSvg("line", {x1: left, x2: right, y1: coordinate, y2: coordinate, class: clean === 0 ? "grid-zero" : "grid-line"}));
      svg.append(textSvg(formatTick(clean, unit), {x: left - 10, y: coordinate + 4, "text-anchor": "end", class: "axis-label"}));
    }

    const bars = shown.filter((item) => (item.type || type) === "bar");
    const spacing = bars.length > 1 ? 3 : 0;
    const barWidth = Math.min(34, Math.max(3, (groupWidth * 0.71 - spacing * (bars.length - 1)) / bars.length));
    const totalBarWidth = barWidth * bars.length + spacing * (bars.length - 1);
    bars.forEach((item, metricIndex) => {
      item.values.forEach((value, index) => {
        if (!Number.isFinite(value)) return;
        const barHeight = Math.abs(y(value) - y(0));
        const note = createSvg("rect", {
          x: center(index) - totalBarWidth / 2 + (barWidth + spacing) * metricIndex,
          y: Math.min(y(value), y(0)) - (barHeight ? 0 : 1),
          width: barWidth,
          height: Math.max(1.5, barHeight),
          rx: Math.min(3, barWidth / 4),
          fill: item.color,
          opacity: index === current ? 1 : 0.84,
        });
        svg.append(note);
      });
    });

    shown.filter((item) => (item.type || type) === "line").forEach((item) => {
      const path = item.values.map((value, i) => Number.isFinite(value)
        ? `${Number.isFinite(item.values[i - 1]) ? "L" : "M"}${center(i)},${y(value)}`
        : "").join(" ");
      svg.append(createSvg("path", {d: path, fill: "none", stroke: item.color, "stroke-width": 2.5, "stroke-linejoin": "round"}));
      item.values.forEach((value, i) => {
        if (!Number.isFinite(value)) return;
        svg.append(createSvg("circle", {cx: center(i), cy: y(value), r: i === current ? 4.2 : 3, stroke: item.color, "stroke-width": 2, fill: "white"}));
      });
    });

    const labelStep = width < 460 && years.length > 6 ? 2 : 1;
    const targets = [];
    years.forEach((year, index) => {
      if (index % labelStep === 0 || index === current) {
        svg.append(textSvg(width < 460 && years.length > 6 ? String(year).slice(-2) : year, {
          x: center(index), y: bottom + 23, "text-anchor": "middle", class: index === current ? "axis-label axis-active" : "axis-label",
        }));
      }
      const target = createSvg("rect", {
        x: left + groupWidth * index, y: top, width: groupWidth, height: bottom - top + 26,
        class: "chart-target", tabindex: 0, role: "img", "data-chart-year": year,
        "aria-label": `FY${year}，${shown.map((item) => `${item.label} ${formatValue(item.values[index], unit)}`).join("，")}`,
      });
      targets.push(target);
      target.addEventListener("pointerenter", () => showTip(index));
      target.addEventListener("pointerleave", () => { if (document.activeElement !== target) hideTip(); });
      target.addEventListener("focus", () => showTip(index));
      target.addEventListener("blur", hideTip);
      target.addEventListener("keydown", (event) => {
        const movement = {ArrowLeft: -1, ArrowRight: 1};
        if (event.key === "Escape") hideTip();
        if (movement[event.key]) {
          event.preventDefault();
          targets[index + movement[event.key]]?.focus();
        }
      });
      svg.append(target);
    });

    function hideTip() {
      tooltip.hidden = true;
    }

    function showTip(index) {
      tooltip.replaceChildren();
      const heading = document.createElement("strong");
      heading.textContent = `FY${years[index]}`;
      tooltip.append(heading);
      for (const item of shown) {
        const line = document.createElement("div");
        line.className = "chart-tooltip-line";
        const dot = document.createElement("span");
        dot.className = "legend-marker";
        dot.style.backgroundColor = item.color;
        const name = document.createElement("span");
        name.textContent = item.label;
        const number = document.createElement("b");
        number.textContent = formatValue(item.values[index], unit);
        line.append(dot, name, number);
        tooltip.append(line);
      }
      tooltip.hidden = false;
      const offset = center(index) + 10 + tooltip.offsetWidth > width ? -tooltip.offsetWidth - 10 : 10;
      tooltip.style.left = `${Math.max(0, center(index) + offset)}px`;
      tooltip.style.top = "35px";
    }
  }

  const resize = new ResizeObserver(draw);
  resize.observe(graph);
  draw();
  return () => resize.disconnect();
}

export {drawSparkline, renderChart};
