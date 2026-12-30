// A small line chart: how far the score moves as a defect grows. No libraries.
const NS = "http://www.w3.org/2000/svg";
const W = 640, H = 260, M = { left: 44, right: 16, top: 14, bottom: 44 };

function el(name, attributes, text) {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

/** points: [{amount, mean, p90, flagged, n}], in order of amount. */
export function draw(host, points, { unit, now, describe }) {
  const xs = points.map((p) => p.amount);
  const lo = Math.min(...xs), hi = Math.max(...xs);
  const top = Math.max(6, Math.ceil(Math.max(...points.map((p) => p.p90)) / 2) * 2);
  const x = (v) => M.left + ((v - lo) / (hi - lo)) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - (v / top) * (H - M.top - M.bottom);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Mean and 90th percentile change of the Ki-67 index for each amount of the chosen defect. The table below holds the same numbers." });
  for (let i = 0; i <= 4; i++) {
    const v = (top * i) / 4;
    svg.append(el("line", { x1: M.left, x2: W - M.right, y1: y(v), y2: y(v), class: "grid" }),
      el("text", { x: M.left - 8, y: y(v) + 4, class: "tick end" }, String(Number(v.toFixed(1)))));
  }
  const path = (key) => points.map((p, i) => `${i ? "L" : "M"}${x(p.amount)},${y(p[key])}`).join("");
  for (const v of xs) svg.append(el("text", { x: x(v), y: H - M.bottom + 18, class: "tick middle" }, String(v)));
  svg.append(el("text", { x: (M.left + W - M.right) / 2, y: H - 6, class: "tick middle" }, unit));
  if (now >= lo && now <= hi) {
    svg.append(el("line", { x1: x(now), x2: x(now), y1: M.top, y2: H - M.bottom, class: "now" }));
  }
  svg.append(el("path", { d: path("p90"), class: "line p90" }), el("path", { d: path("mean"), class: "line mean" }));
  for (const p of points) {
    for (const key of ["p90", "mean"]) svg.append(el("circle", { cx: x(p.amount), cy: y(p[key]), r: 4, class: `dot ${key}` }));
  }

  const tip = document.createElement("div");
  tip.className = "tip";
  tip.hidden = true;
  const show = (p) => {
    tip.replaceChildren(...describe(p).map((line) => Object.assign(document.createElement("div"), { textContent: line })));
    tip.hidden = false;
    tip.classList.toggle("left", x(p.amount) > W / 2);
    tip.style.setProperty("--x", `${(100 * x(p.amount)) / W}%`);
  };
  const width = (W - M.left - M.right) / points.length;
  for (const p of points) {
    const hit = el("rect", { x: x(p.amount) - width / 2, y: M.top, width, height: H - M.top - M.bottom, class: "hit", tabindex: 0,
      "aria-label": describe(p).join(", ") });
    hit.addEventListener("pointerenter", () => show(p));
    hit.addEventListener("focus", () => show(p));
    hit.addEventListener("pointerleave", () => { tip.hidden = true; });
    hit.addEventListener("blur", () => { tip.hidden = true; });
    svg.append(hit);
  }
  const key = document.createElement("p");
  key.className = "legend";
  for (const [name, label] of [["mean", "average change"], ["p90", "9 of 10 tiles change by less than this"]]) {
    const mark = Object.assign(document.createElement("span"), { className: `swatch line-${name}` });
    const item = document.createElement("span");
    item.append(mark, label);
    key.append(item);
  }
  host.replaceChildren(key, svg, tip);
}
