// Browser twin of src/slideqc/degrade.py: damage an image by a known amount.
// rgba is a Uint8ClampedArray; every function returns a new one. JPEG is done with the
// browser's own encoder in app.mjs, so it is not part of the parity test.
import { gaussian } from "./ihc.mjs";
import { brightest } from "./qc.mjs";

const round = (v) => Math.floor(Math.min(Math.max(v, 0), 255) + 0.5);
const INK = { blue: [0.28, 0.33, 0.80], green: [0.18, 0.60, 0.35], black: [0.12, 0.12, 0.13] };

function perPixel(rgba, w, h, fn) {
  const out = new Uint8ClampedArray(rgba);
  for (let p = 0; p < w * h; p++) for (let c = 0; c < 3; c++) out[4 * p + c] = fn(rgba[4 * p + c], c, p);
  return out;
}

function blurred(rgba, w, h, sigma) {
  return [0, 1, 2].map((c) => {
    const channel = new Float64Array(w * h);
    for (let p = 0; p < w * h; p++) channel[p] = rgba[4 * p + c];
    return gaussian(channel, w, h, sigma);
  });
}

function band(w, h, area) {
  const out = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    const centre = 0.5 + 0.08 * Math.sin((2 * Math.PI * (y + 0.5)) / h);
    for (let x = 0; x < w; x++) out[y * w + x] = Math.abs((x + 0.5) / w - centre) <= area / 2 ? 1 : 0;
  }
  return out;
}

export const DEFECTS = {
  blur(rgba, w, h, amount) {
    if (amount <= 0) return new Uint8ClampedArray(rgba);
    const soft = blurred(rgba, w, h, amount);
    return perPixel(rgba, w, h, (_, c, p) => round(soft[c][p]));
  },
  local_blur(rgba, w, h, amount) {
    const inside = band(w, h, amount / 100), soft = blurred(rgba, w, h, 5);
    return perPixel(rgba, w, h, (v, c, p) => (inside[p] ? round(soft[c][p]) : v));
  },
  stain: (rgba, w, h, amount) => perPixel(rgba, w, h, (v) =>
    amount === 0 ? v : round(255 * (Math.max(v, 1) / 255) ** (1 + amount / 100))),
  warm(rgba, w, h, amount) {
    const gain = [1 + amount / 100, 1, 1 - amount / 100];
    return perPixel(rgba, w, h, (v, c) => round(v * gain[c]));
  },
  dark: (rgba, w, h, amount) => perPixel(rgba, w, h, (v) => round(v * (1 - amount / 100))),
  pen(rgba, w, h, amount, colour = "blue") {
    const inside = band(w, h, amount / 100), ink = INK[colour];
    return perPixel(rgba, w, h, (v, c, p) => (inside[p] ? round(v * ink[c]) : v));
  },
  fold(rgba, w, h, amount) {
    const inside = band(w, h, amount / 100), soft = blurred(rgba, w, h, 1.5);
    const glass = brightest(rgba, w * h).map((v) => Math.max(v, 180));
    return perPixel(rgba, w, h, (v, c, p) => {
      if (!inside[p]) return v;
      const y = Math.floor(p / w), x = p - y * w;
      return round((soft[c][p] * soft[c][y * w + w - 1 - x] * soft[c][(h - 1 - y) * w + x]) / glass[c] ** 2);
    });
  },
  bubble(rgba, w, h, amount) {
    const soft = blurred(rgba, w, h, 2.5), radius = Math.sqrt(amount / 100 / Math.PI);
    return perPixel(rgba, w, h, (v, c, p) => {
      const y = Math.floor(p / w), x = p - y * w;
      const d = Math.sqrt(((x + 0.5) / w - 0.5) ** 2 + ((y + 0.5) / h - 0.5) ** 2);
      if (d >= radius) return v;
      return d > radius - 0.012 ? 60 : round(0.45 * soft[c][p] + 0.55 * 215);
    });
  },
  lost_tissue(rgba, w, h, amount) {
    const inside = band(w, h, amount / 100), glass = brightest(rgba, w * h);
    return perPixel(rgba, w, h, (v, c, p) => (inside[p] ? glass[c] : v));
  },
};
