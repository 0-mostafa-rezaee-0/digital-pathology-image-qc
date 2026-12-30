// Browser twin of src/slideqc/features.py and decide.py. Same steps, same numbers.
// tests/test_web_parity.py runs both on the same images and compares them.
import { gaussian } from "./ihc.mjs";

const CELL = 128, BLOCK = 32, TISSUE_OD = 0.04;
export const FLAGS = ["ok", "empty", "ink", "thick", "blurred"];
export const FEATURES = ["tissue", "od_red", "od_green", "od_blue", "od_spread", "dark",
  "detail_1", "detail_2", "detail_4", "focus", "green_over_red", "blue_over_green", "gaps"];

function edges(length) {
  const n = Math.max(1, Math.floor(length / CELL + 0.5));
  return Array.from({ length: n + 1 }, (_, i) => Math.floor((i * length) / n));
}

/** 99th percentile of each channel, lower value at the rank. */
export function brightest(rgba, n) {
  const rank = Math.floor((n - 1) * 0.99);
  return [0, 1, 2].map((c) => {
    const hist = new Uint32Array(256);
    for (let p = 0; p < n; p++) hist[rgba[4 * p + c]]++;
    let seen = 0, v = 0;
    for (; v < 256; v++) { seen += hist[v]; if (seen > rank) break; }
    return v;
  });
}

function cellMean(img, w, rows, cols) {
  const out = [];
  for (let r = 0; r + 1 < rows.length; r++) for (let c = 0; c + 1 < cols.length; c++) {
    let s = 0;
    for (let y = rows[r]; y < rows[r + 1]; y++) for (let x = cols[c]; x < cols[c + 1]; x++) s += img[y * w + x];
    out.push(s / ((rows[r + 1] - rows[r]) * (cols[c + 1] - cols[c])));
  }
  return out;
}

/** 25th percentile per cell, lower value at the rank. */
function cellQuartile(img, w, rows, cols) {
  const out = [];
  for (let r = 0; r + 1 < rows.length; r++) for (let c = 0; c + 1 < cols.length; c++) {
    const wide = cols[c + 1] - cols[c], cell = new Float64Array((rows[r + 1] - rows[r]) * wide);
    for (let y = rows[r], k = 0; y < rows[r + 1]; y++, k += wide) cell.set(img.subarray(y * w + cols[c], y * w + cols[c + 1]), k);
    out.push(cell.sort()[Math.floor((cell.length - 1) / 4)]);
  }
  return out;
}

function inkMap(od, w, h) {
  const out = new Float64Array(w * h);
  const bh = Math.floor(h / BLOCK), bw = Math.floor(w / BLOCK);
  for (let r = 0; r < bh; r++) for (let c = 0; c < bw; c++) {
    const mean = od.map((channel) => {
      let s = 0;
      for (let y = r * BLOCK; y < (r + 1) * BLOCK; y++) for (let x = c * BLOCK; x < (c + 1) * BLOCK; x++) s += channel[y * w + x];
      return s / (BLOCK * BLOCK);
    });
    const total = mean[0] + mean[1] + mean[2], low = Math.min(...mean), high = Math.max(...mean);
    const greenRed = mean[1] / (mean[0] + 0.02), blueRed = mean[2] / (mean[0] + 0.02);
    const ink = (total > 0.60 && greenRed < 0.92 && blueRed < 0.25) ||
      (total > 0.45 && greenRed < 0.60 && blueRed < 0.90) || (low > 0.75 && high < 1.2 * low);
    if (!ink) continue;
    for (let y = r * BLOCK; y < (r + 1) * BLOCK; y++) out.fill(1, y * w + c * BLOCK, y * w + (c + 1) * BLOCK);
  }
  return out;
}

function gridStrength(grey, w, h, stepX) {
  // stepX: compare neighbours along a row; otherwise along a column.
  const length = stepX ? w : h, lines = stepX ? h : w;
  const at = stepX ? (line, i) => grey[line * w + i] : (line, i) => grey[i * w + line];
  const extra = new Float64Array(length - 3);
  for (let line = 0; line < lines; line++) for (let i = 0; i < extra.length; i++) {
    const a = Math.abs(at(line, i + 1) - at(line, i)), b = Math.abs(at(line, i + 2) - at(line, i + 1));
    const c = Math.abs(at(line, i + 3) - at(line, i + 2));
    extra[i] += Math.max(b - (a + c) / 2, 0) / lines;
  }
  const sum = new Float64Array(8), count = new Float64Array(8);
  extra.forEach((v, i) => { sum[i % 8] += v; count[i % 8]++; });
  const m = [...sum].map((v, i) => v / count[i]), top = Math.max(...m);
  const others = (m.reduce((a, b) => a + b, 0) - top) / 7;
  return others > 1e-9 ? top / others : 1;
}

function blockiness(rgba, w, h) {
  if (Math.min(w, h) < 32) return 1;
  const grey = new Float64Array(w * h);
  for (let p = 0; p < w * h; p++) grey[p] = rgba[4 * p] + rgba[4 * p + 1] + rgba[4 * p + 2];
  return Math.min(gridStrength(grey, w, h, true), gridStrength(grey, w, h, false));
}

export function measure(rgba, w, h) {
  const n = w * h, rows = edges(h), cols = edges(w);
  const white = brightest(rgba, n).map((v) => Math.max(v, 180));
  const od = white.map((glass, c) => {
    const table = Float64Array.from({ length: 256 }, (_, v) => Math.max(-Math.log10(Math.max(v, 1) / glass), 0));
    const out = new Float64Array(n);
    for (let p = 0; p < n; p++) out[p] = table[rgba[4 * p + c]];
    return out;
  });
  const mean = new Float64Array(n);
  for (let p = 0; p < n; p++) mean[p] = (od[0][p] + od[1][p] + od[2][p]) / 3;
  const [g1, g2, g4, g8] = [1, 2, 4, 8].map((s) => gaussian(mean, w, h, s));
  const cell = (img) => cellMean(img, w, rows, cols);
  const detail = [[g1, g2], [g2, g4], [g4, g8]].map(([a, b]) =>
    cell(a.map((v, p) => (v - b[p]) ** 2)).map((e) => Math.log10(e + 1e-8)));
  const m = cell(mean), m2 = cell(mean.map((v) => v * v));
  const spread = m.map((v, i) => Math.sqrt(Math.max(m2[i] - v * v, 0)));
  const [r, g, b] = od.map(cell);
  const tissue = cell(g2.map((v) => (v > TISSUE_OD ? 1 : 0))), dark = cell(mean.map((v) => (v > 0.7 ? 1 : 0)));
  const gaps = cellQuartile(g2, w, rows, cols);
  const values = m.map((_, i) => [tissue[i], r[i], g[i], b[i], spread[i], dark[i],
    detail[0][i], detail[1][i], detail[2][i], detail[0][i] - Math.log10(spread[i] ** 2 + 1e-6),
    g[i] / (r[i] + 0.05), b[i] / (g[i] + 0.05), gaps[i]]);
  return { rows, cols, values, ink: cell(inkMap(od, w, h)), white, blockiness: blockiness(rgba, w, h) };
}

export function flagCells(grid, t) {
  const gaps = grid.values.map((v) => v[12]), typical = [...gaps].sort((a, b) => a - b)[Math.floor((gaps.length - 1) / 2)];
  return grid.values.map((v, i) => {
    if (grid.ink[i] >= t.ink_cell) return 2;
    if (v[0] < t.tissue_cell) return 1;
    const layered = v[12] > t.gaps_cell || (v[12] > 2 * typical && v[12] > t.gaps_relative_floor);
    if (layered || (v[1] + v[2] + v[3]) / 3 > t.thick_cell) return 3;
    return v[9] < t.focus_cell || v[6] < t.detail_cell ? 4 : 0;
  });
}

/** Turn measurements into a call with reasons. `stain` is "ihc" or "he". */
export function decide(grid, thresholds, stain) {
  const { stain: perStain, ...shared } = thresholds, t = { ...shared, ...perStain[stain] };
  const cells = flagCells(grid, t), n = cells.length;
  const count = (code) => cells.filter((v) => v === code).length;
  const counted = n - count(1), share = {};
  for (const [name, code] of [["ink", 2], ["thick", 3], ["blurred", 4]]) share[name] = counted ? count(code) / counted : 0;
  const flagged = share.ink + share.thick + share.blurred;
  const low = Math.min(...grid.white), high = Math.max(...grid.white), percent = (v) => (100 * v).toFixed(0);
  const reject = [], review = [];
  if (counted / n < t.tissue_reject) reject.push("Almost no tissue in the image");
  else if (flagged > 1 - t.usable_reject) reject.push(`Only ${percent(1 - flagged)}% of the tissue is usable`);
  const words = { ink: "covered by pen ink", thick: "too dark (fold, clot or thick tissue)", blurred: "out of focus" };
  for (const name of ["ink", "thick", "blurred"]) {
    if (share[name] > 0 && flagged > t.flagged_review) review.push(`${percent(share[name])}% of the tissue is ${words[name]}`);
  }
  if (grid.blockiness > t.blockiness_review) review.push("Heavy JPEG compression");
  const notes = [];
  if (low < t.glass_dark_note) notes.push("The background is dark or tinted, or there is no clear glass to compare with");
  if (high - low > t.glass_cast_note) notes.push("Colour cast");
  return { call: reject.length ? "reject" : review.length ? "review" : "pass", reasons: [...reject, ...review], notes,
    cells, usable_share: counted ? 1 - flagged : 0, tissue_cells: counted };
}

/** Index of the cell that holds a pixel position. */
export function cellAt(grid, row, col) {
  const find = (e, v) => { let i = 0; while (i + 2 < e.length && v >= e[i + 1]) i++; return i; };
  return find(grid.rows, row) * (grid.cols.length - 1) + find(grid.cols, col);
}
