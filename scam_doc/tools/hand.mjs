// Single-line (centre-line) handwriting from EMS/Hershey SVG fonts (SIL OFL), so text can be drawn stroke by stroke.
import fs from "node:fs";
const cache = {};
export function loadFont(file) {
  if (cache[file]) return cache[file];
  const s = fs.readFileSync(file, "utf8");
  const adv0 = +(/<font [^>]*horiz-adv-x="([\d.]+)"/.exec(s) || [0, 500])[1];
  const g = {};
  for (const m of s.matchAll(/<glyph ([^>]*?)\/?>/g)) {
    const a = m[1];
    const u = /unicode="([^"]*)"/.exec(a); if (!u) continue;
    let ch = u[1].replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16))).replace(/&apos;/g, "'");
    const adv = +((/horiz-adv-x="([\d.-]+)"/.exec(a) || [0, adv0])[1]);
    const d = (/ d="([^"]*)"/.exec(a) || [0, ""])[1];
    g[ch] = { adv, d };
  }
  return (cache[file] = g);
}
// returns {strokes:[d...], width} in font units scaled by size/1000, baseline at y=0, y down
export function textStrokes(font, text, size, opts = {}) {
  const k = size / 1000, track = opts.track || 0;
  let x = 0; const strokes = [];
  for (const ch of text) {
    const gl = font[ch] || font["?"]; if (!gl) { x += 300 * k; continue; }
    if (gl.d) {
      // split into subpaths at M; transform coords (x + gx*k, -gy*k)
      const toks = gl.d.match(/[MLCQZmlcqz]|-?[\d.]+(?:e-?\d+)?/g) || [];
      let cur = "", cmd = "", nums = [];
      const flush = () => { if (cur.trim()) strokes.push(cur.trim()); cur = ""; };
      let i = 0;
      while (i < toks.length) {
        const t = toks[i];
        if (/[A-Za-z]/.test(t)) { cmd = t; i++; if (cmd === "M") flush(); if (/[Zz]/.test(cmd)) cur += " Z"; continue; }
        const n = cmd === "C" ? 6 : cmd === "Q" ? 4 : 2;
        const p = toks.slice(i, i + n).map(Number); i += n;
        const pts = []; for (let j = 0; j < p.length; j += 2) pts.push(`${(x + p[j] * k).toFixed(1)} ${(-p[j + 1] * k).toFixed(1)}`);
        cur += ` ${cmd} ${pts.join(" ")}`; if (cmd === "M") cmd = "L";
      }
      flush();
    }
    x += gl.adv * k + track;
  }
  return { strokes, width: x };
}
