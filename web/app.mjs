import { draw } from "./chart.mjs";
import { CONTROLS } from "./controls.mjs";

const MAX_SIDE = 1024; // larger images are cut to their centre
const COLOURS = { 2: [0, 114, 178], 3: [213, 94, 0], 4: [204, 121, 167] };
const $ = (id) => document.getElementById(id);
const canvas = $("view");
const ctx = canvas.getContext("2d", { willReadFrequently: true });
const worker = new Worker("worker.mjs", { type: "module" });

let thresholds, params, study, image = null, shown = null, before = null, job = 0, busy = false, waiting = false;

async function getJson(url) {
  const reply = await fetch(url);
  if (!reply.ok) throw new Error(`${url}: ${reply.status}`);
  return reply.json();
}

const percent = (s) => (s && s.nuclei ? `${s.labeling_index.toFixed(1)}%` : "none");

function toCanvas(source, width, height, x = 0, y = 0) {
  const c = Object.assign(document.createElement("canvas"), { width, height });
  const context = c.getContext("2d", { willReadFrequently: true });
  context.drawImage(source, x, y);
  return { c, context };
}

async function open(blob, name, stain) {
  let bitmap;
  try {
    bitmap = await createImageBitmap(blob);
  } catch {
    $("status").textContent = "This file could not be read as an image.";
    return;
  }
  const width = Math.min(bitmap.width, MAX_SIDE), height = Math.min(bitmap.height, MAX_SIDE);
  const { c, context } = toCanvas(bitmap, width, height,
    Math.floor((width - bitmap.width) / 2), Math.floor((height - bitmap.height) / 2));
  image = { name, stain, width, height, canvas: c, rgba: context.getImageData(0, 0, width, height).data,
    cut: width < bitmap.width || height < bitmap.height };
  before = null;
  $("stain").value = stain;
  resetAmount();
  run();
}

/** JPEG cannot be written in plain code here, so the browser's encoder does it. */
async function compress(quality) {
  const blob = await new Promise((done) => image.canvas.toBlob(done, "image/jpeg", quality / 100));
  const { context } = toCanvas(await createImageBitmap(blob), image.width, image.height);
  return context.getImageData(0, 0, image.width, image.height).data;
}

/** One request at a time. A newer slider position replaces an older one that is waiting. */
async function run() {
  if (!image) return;
  if (busy) { waiting = true; return; }
  busy = true;
  const mine = ++job, defect = $("defect").value, amount = Number($("amount").value), current = image;
  $("status").textContent = "Checking…";
  let rgba = current.rgba, apply = defect;
  if (defect === "jpeg") {
    apply = null;
    try {
      if (amount > 0) rgba = await compress(100 - amount);
    } catch {
      busy = false;
      $("status").textContent = "This browser could not compress the image.";
      return;
    }
  }
  worker.postMessage({ job: mine, rgba, width: current.width, height: current.height, stain: current.stain,
    defect: apply, amount, thresholds, params });
  worker.onmessage = ({ data }) => {
    busy = false;
    if (current === image) {
      if (data.error) $("status").textContent = "Something went wrong while checking this image.";
      else {
        shown = data;
        if (amount === 0) before = data.all ?? null;
        $("status").textContent = current.name + (current.cut ? `, centre ${current.width} × ${current.height} pixels only` : "");
        render();
      }
    }
    if (waiting) { waiting = false; run(); }
  };
}

function render() {
  const { call, reasons, notes, all, usable } = shown;
  $("call").textContent = { pass: "✓ Pass", review: "! Review", reject: "✕ Reject" }[call];
  $("call").dataset.call = call;
  $("reasons").replaceChildren(...(reasons.length ? reasons : ["Nothing found that would make this image unfit to score."])
    .map((text) => Object.assign(document.createElement("li"), { textContent: text })));
  const scored = Boolean(all);
  $("notes").textContent = notes.length ? `Also noted, without changing the call: ${notes.join(". ")}.` : "";
  $("scores").hidden = !scored;
  $("noScore").hidden = scored;
  if (scored) {
    $("before").textContent = before ? percent(before) : "–";
    $("after").textContent = percent(all);
    $("usable").textContent = percent(usable);
    $("usableNote").textContent = `${usable.nuclei} nuclei`;
    $("nuclei").textContent = all.nuclei;
    const both = before && before.nuclei && all.nuclei;
    const shift = both ? all.labeling_index - before.labeling_index : null;
    $("shift").textContent = shift === null ? "" : Math.abs(shift) < 0.05 ? "no change" : `${shift > 0 ? "+" : "−"}${Math.abs(shift).toFixed(1)} points`;
    $("nucleiNote").textContent = before ? `${before.nuclei} in the original` : "";
  }
  paint();
}

function paint() {
  const { width, height } = image, { rows, cols, cells } = shown;
  canvas.width = width; canvas.height = height;
  const out = new ImageData(new Uint8ClampedArray(shown.pixels), width, height);
  if ($("cells").checked) {
    const n = cols.length - 1;
    cells.forEach((code, i) => {
      const colour = COLOURS[code];
      if (!colour) return;
      const r = Math.floor(i / n), c = i % n;
      for (let y = rows[r]; y < rows[r + 1]; y++) for (let x = cols[c]; x < cols[c + 1]; x++) {
        const edge = y - rows[r] < 3 || rows[r + 1] - y <= 3 || x - cols[c] < 3 || cols[c + 1] - x <= 3;
        const p = 4 * (y * width + x), mix = edge ? 1 : 0.28;
        for (let k = 0; k < 3; k++) out.data[p + k] = out.data[p + k] * (1 - mix) + colour[k] * mix;
      }
    });
  }
  ctx.putImageData(out, 0, 0);
}

function labelAmount() {
  $("amountText").textContent = CONTROLS[$("defect").value].text(Number($("amount").value));
}

function resetAmount() {
  $("amount").value = CONTROLS[$("defect").value].start;
  labelAmount();
  drawStudy();
}

function drawStudy() {
  const key = $("defect").value, entry = study.defects[key], now = Number($("amount").value);
  $("studyText").textContent = entry.summary;
  draw($("chart"), entry.points, { unit: entry.unit, now, describe: (p) => [
    `${p.amount} (${entry.unit})`, `average change ${p.mean.toFixed(1)} points`,
    `9 of 10 tiles below ${p.p90.toFixed(1)}`, `not passed by QC: ${p.flagged.toFixed(0)}%`] });
  const table = document.createElement("table");
  const row = (cells, tag) => {
    const tr = document.createElement("tr");
    tr.append(...cells.map((text) => Object.assign(document.createElement(tag), { textContent: text })));
    return tr;
  };
  table.append(row([entry.unit, "Average change", "90th percentile", "Nuclei found", "Review or reject"], "th"),
    ...entry.points.map((p) => row([p.amount, `${p.mean.toFixed(1)} points`, `${p.p90.toFixed(1)} points`,
      `${p.nuclei.toFixed(0)}% of original`, `${p.flagged.toFixed(0)}%`], "td")));
  $("table").replaceChildren(table);
}

function chooseDefect() {
  const c = CONTROLS[$("defect").value], slider = $("amount");
  slider.min = c.min; slider.max = c.max; slider.step = c.step;
  $("about").textContent = c.about;
  resetAmount();
  run();
}

function fillTrust() {
  $("limits").replaceChildren(...study.limits.map((text) => Object.assign(document.createElement("li"), { textContent: text })));
  const rows = [["Real defect", "Patches", "Flagged"], ...study.real.map((r) => [r.name, r.n, `${r.flagged.toFixed(0)}%`])];
  $("real").replaceChildren(...rows.map((cells, i) => {
    const tr = document.createElement("tr");
    tr.append(...cells.map((text) => Object.assign(document.createElement(i ? "td" : "th"), { textContent: text })));
    return tr;
  }));
}

function press(button) {
  for (const b of $("samples").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b === button));
}

async function start() {
  worker.onerror = () => { busy = false; $("status").textContent = "The page could not start its calculations. Please reload."; };
  let samples;
  [thresholds, params, study, samples] = await Promise.all(
    ["thresholds.json", "params.json", "study.json", "samples/index.json"].map(getJson));
  for (const [key, c] of Object.entries(CONTROLS)) $("defect").append(new Option(c.name, key));
  for (const sample of samples) {
    const src = `samples/${sample.file}`;
    const button = Object.assign(document.createElement("button"), { type: "button" });
    const label = document.createElement("span");
    label.textContent = sample.title;
    button.append(Object.assign(document.createElement("img"), { src, alt: "" }), label);
    button.addEventListener("click", async () => {
      press(button);
      open(await (await fetch(src)).blob(), sample.title, sample.stain);
    });
    $("samples").append(button);
  }
  $("file").addEventListener("change", ({ target }) => {
    if (target.files[0]) { press(null); open(target.files[0], target.files[0].name, $("stain").value); }
    target.value = "";
  });
  $("stain").addEventListener("change", () => { if (image) { image.stain = $("stain").value; before = null; resetAmount(); run(); } });
  $("defect").addEventListener("change", chooseDefect);
  $("amount").addEventListener("input", () => { labelAmount(); drawStudy(); run(); });
  $("cells").addEventListener("change", () => { if (shown) paint(); });
  fillTrust();
  chooseDefect();
  $("samples").querySelector("button").click();
}

start().catch(() => { $("status").textContent = "The page could not load its files. Please reload."; });
