// Runs web/app.mjs against a very small stand-in for a web page, so that the page logic can be
// tested without a browser. It checks wiring, not looks. Prints what the page would show.
import { readFileSync } from "node:fs";

const web = new URL("../web/", import.meta.url);
const html = readFileSync(new URL("index.html", web), "utf8");
const [, , steps] = process.argv; // JSON list of [element id, new value]

class Node {
  constructor(tag = "div") {
    Object.assign(this, { tag, children: [], dataset: {}, attributes: {}, listeners: {}, hidden: false, checked: true, textContent: "", value: "" });
    this.classList = { toggle() {} };
    this.style = { setProperty() {} };
  }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(k, v) { this.attributes[k] = String(v); }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  async fire(name) { await this.listeners[name]?.({ target: this }); }
  querySelectorAll(tag) { return this.children.flatMap((c) => (c instanceof Node ? [...(c.tag === tag ? [c] : []), ...c.querySelectorAll(tag)] : [])); }
  querySelector(tag) { return this.querySelectorAll(tag)[0]; }
  click() { return this.fire("click"); }
  get text() { return [this.textContent, ...this.children.map((c) => (c instanceof Node ? c.text : String(c)))].filter(Boolean).join(" "); }
  getContext() {
    const canvas = this;
    return {
      drawImage(source) { canvas.pixels = source.pixels; },
      getImageData: (x, y, w, h) => ({ data: new Uint8ClampedArray(canvas.pixels), width: w, height: h }),
      putImageData(image) { canvas.shown = image.data; },
    };
  }
}

const ids = Object.fromEntries([...html.matchAll(/<(\w+)[^>]*\bid="(\w+)"/g)].map((m) => [m[2], new Node(m[1])]));
ids.stain.value = "ihc";
globalThis.document = { getElementById: (id) => ids[id] ?? null, createElement: (t) => new Node(t), createElementNS: (_, t) => new Node(t) };
globalThis.Option = class extends Node {
  constructor(text, value) { super("option"); this.textContent = text; this.value = value; if (!ids.defect.value) ids.defect.value = value; }
};
globalThis.ImageData = class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
const tile = JSON.parse(readFileSync(0, "utf8")); // {w, h, rgba}
globalThis.createImageBitmap = async () => ({ width: tile.w, height: tile.h, pixels: Buffer.from(tile.rgba, "base64") });
globalThis.fetch = async (url) => ({ ok: true, json: async () => JSON.parse(readFileSync(new URL(url, web), "utf8")), blob: async () => ({}) });
const { analyse } = await import("../web/worker.mjs");
let running = 0;
globalThis.Worker = class {
  postMessage(data) {
    running++;
    setTimeout(() => { running--; this.onmessage({ data: { job: data.job, ...analyse(data) } }); }, 0);
  }
};

const settle = async () => { do await new Promise((r) => setTimeout(r, 5)); while (running); };
const shown = () => Object.fromEntries(["status", "call", "reasons", "before", "after", "shift", "usable", "nuclei", "amountText", "studyText", "limits", "table"].map((id) => [id, ids[id].text]));

await import("../web/app.mjs");
await settle();
const log = [shown()];
for (const [id, value] of JSON.parse(steps ?? "[]")) {
  ids[id].value = value;
  await ids[id].fire(id === "amount" ? "input" : "change");
  await settle();
  log.push({ ...shown(), scoresHidden: ids.scores.hidden, painted: Boolean(ids.view.shown) });
}
console.log(JSON.stringify({ log, samples: ids.samples.querySelectorAll("button").length, defects: ids.defect.children.length }));
