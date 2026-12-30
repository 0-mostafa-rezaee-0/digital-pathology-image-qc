// Reads {w, h, rgba (base64), stain, defect, amount} on stdin and prints what the browser
// code measures and decides. Used by test_web_parity.py.
import { readFileSync } from "node:fs";
import { analyse } from "../web/worker.mjs";
import { measure } from "../web/qc.mjs";

const { w, h, rgba, stain, defect, amount } = JSON.parse(readFileSync(0, "utf8"));
const file = (name) => JSON.parse(readFileSync(new URL(`../web/${name}`, import.meta.url), "utf8"));
const report = analyse({ rgba: new Uint8ClampedArray(Buffer.from(rgba, "base64")), width: w, height: h, stain,
  defect, amount, thresholds: file("thresholds.json"), params: file("params.json") });
const pixels = Buffer.from(report.pixels).toString("base64");
console.log(JSON.stringify({ ...report, pixels, grid: measure(report.pixels, w, h) }));
