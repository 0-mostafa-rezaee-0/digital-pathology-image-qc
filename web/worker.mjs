// Runs the slow steps off the main thread so the page stays responsive.
import { DEFECTS } from "./degrade.mjs";
import { findNuclei, summarize } from "./ihc.mjs";
import { cellAt, decide, measure } from "./qc.mjs";

/** Damage (if asked), check, and for Ki-67 images also score. */
export function analyse({ rgba, width, height, stain, defect, amount, thresholds, params }) {
  const pixels = defect && amount !== 0 ? DEFECTS[defect](rgba, width, height, amount) : rgba;
  const grid = measure(pixels, width, height), report = decide(grid, thresholds, stain);
  const out = { pixels, rows: grid.rows, cols: grid.cols, ...report };
  if (stain !== "ihc") return out;
  const { nuclei } = findNuclei(pixels, width, height, params);
  const usable = nuclei.filter((n) => report.cells[cellAt(grid, n.row, n.col)] === 0);
  out.all = summarize(nuclei, params);
  out.usable = summarize(usable, params);
  const reasons = [...out.reasons];
  if (usable.length < thresholds.nuclei_review) reasons.push(`Only ${usable.length} usable nuclei, so chance alone can move the index`);
  if (nuclei.length) {
    const depth = nuclei.map((n) => n.blue + n.dab).sort((a, b) => a - b)[Math.floor((nuclei.length - 1) / 2)];
    if (depth < thresholds.nuclei_pale_review) reasons.push("Nuclei are stained much paler than usual");
    if (depth > thresholds.nuclei_dark_review) reasons.push("Nuclei are stained much darker than usual");
    out.nuclear_stain = depth;
  }
  if (reasons.length && out.call === "pass") out.call = "review";
  out.reasons = reasons;
  return out;
}

if (typeof self !== "undefined" && "postMessage" in self) {
  self.onmessage = ({ data }) => {
    try {
      self.postMessage({ job: data.job, ...analyse(data) });
    } catch (error) {
      self.postMessage({ job: data.job, error: String(error) });
    }
  };
}
