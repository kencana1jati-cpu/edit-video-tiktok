// Builds index.html for the scam-awareness documentary (yellow-paper investigation board).
// All on-screen text is Malaysian Malay, handwritten stroke by stroke from centre-line (single-stroke) fonts.
// NO subtitles / dialogue captions are generated anywhere.
// Usage: node tools/gen.mjs   (run from scam_doc/)
import fs from "node:fs";
import { createRequire } from "node:module";
import { loadFont, textStrokes } from "./hand.mjs";
const require = createRequire(import.meta.url);
const rough = require("../.work/npm/node_modules/roughjs/bundled/rough.cjs.js");

const FD = ".work/npm/node_modules/hersheytext/svg_fonts/";
const FONTS = { felix: loadFont(FD + "EMSFelix.svg"), elfin: loadFont(FD + "EMSElfin.svg"), read: loadFont(FD + "EMSReadability.svg") };
const INK = "#25221D", RED = "#B83232", BROWN = "#59452E", PENCIL = "#4b4134", GREEN = "#2e6a3a";
const DUR = 105.0;                     // film length (speech ends 97.54; closing card holds to 105)
const IV_END = 100.54;                 // interview.mp4 length
const STORY_A = 34.07, STORY_B = 75.2; // cutout range (out time)

const world = [], fgParts = {}, tl = [], cues = [], draws = [];
let uid = 0; const nid = (p) => `${p}${++uid}`;
let seed = 7; const gen = rough.generator();
const Z = (c, r) => ({ x: c * 1080, y: r * 1920 });
const f1 = (n) => +n.toFixed(1);

// ---------- torn-paper polygons (deterministic) ----------
function prng(s) { return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function tornPts(n, amp, s, outside = false) { // points around a box in %; amp in %
  const r = prng(s), pts = [];
  const j = () => (outside ? -1.5 : r() * amp);
  for (let i = 0; i < n; i++) pts.push([(100 * i) / n, j()]);
  for (let i = 0; i < n; i++) pts.push([100 - j(), (100 * i) / n]);
  for (let i = 0; i < n; i++) pts.push([100 - (100 * i) / n, 100 - j()]);
  for (let i = 0; i < n; i++) pts.push([j(), 100 - (100 * i) / n]);
  return "polygon(" + pts.map(([x, y]) => `${x.toFixed(2)}% ${y.toFixed(2)}%`).join(",") + ")";
}

// ---------- handwriting ----------
function hw(layer, text, o) {
  const font = FONTS[o.font || "felix"]; let size = o.size || 64; const maxW = o.maxW || 780;
  let t = textStrokes(font, text, size);
  if (t.width > maxW) { size = (size * maxW) / t.width; t = textStrokes(font, text, size); }
  const sw = o.sw || Math.max(2.4, size * 0.06), pad = sw + 6;
  const w = t.width + pad * 2, h = size * 1.25 + pad * 2;
  let x = o.x; if (o.anchor === "c") x -= w / 2; if (o.anchor === "r") x -= w;
  const id = o.id || nid("hw"), col = o.color || INK, d = o.dur || Math.min(2.2, 0.18 + text.length * 0.065);
  const op = o.opacity ?? 1;
  const paths = t.strokes.map((s) => `<path class="s" d="${s}"/>`).join("");
  const html = `<svg id="${id}" class="ink" data-draw data-t="${o.t}" data-d="${d}" width="${f1(w)}" height="${f1(h)}" style="left:${f1(x)}px;top:${f1(o.y)}px;${o.rot ? `rotate:${o.rot}deg;` : ""}opacity:${op}" overflow="visible"><g transform="translate(${f1(pad)} ${f1(pad + size * 0.86)})" stroke="${col}" stroke-width="${f1(sw)}" fill="none" stroke-linecap="round" stroke-linejoin="round">${paths}</g></svg>`;
  push(layer, html);
  cues.push({ t: o.t, d, k: col === RED || size >= 100 ? "marker" : o.font === "elfin" ? "pencil" : "pen" });
  return { x, y: o.y, w, h, size, id, end: o.t + d };
}
// ---------- sketches (rough.js + hand-authored paths) ----------
function R(shape, ...a) { const opts = Object.assign({ roughness: 1.15, bowing: 1.2, seed: ++seed, disableMultiStroke: false }, a.pop()); return gen.toPaths(gen[shape](...a, opts)).map((p) => p.d); }
const roundRect = (x, y, w, h, r) => `M${x + r} ${y} L${x + w - r} ${y} Q${x + w} ${y} ${x + w} ${y + r} L${x + w} ${y + h - r} Q${x + w} ${y + h} ${x + w - r} ${y + h} L${x + r} ${y + h} Q${x} ${y + h} ${x} ${y + h - r} L${x} ${y + r} Q${x} ${y} ${x + r} ${y} Z`;
function draw(layer, items, o) { // items: [{d:[...], c, w}]
  const id = o.id || nid("dr"), d = o.dur || 1.0;
  const g = items.map((it) => `<g stroke="${it.c || o.color || INK}" stroke-width="${it.w || o.sw || 3.2}" fill="none" stroke-linecap="round" stroke-linejoin="round"${it.op ? ` opacity="${it.op}"` : ""}>${it.d.map((p) => `<path class="s" d="${p}"/>`).join("")}</g>`).join("");
  push(layer, `<svg id="${id}" class="ink" data-draw data-t="${o.t}" data-d="${d}" width="${o.w}" height="${o.h}" viewBox="0 0 ${o.w} ${o.h}" style="left:${o.x}px;top:${o.y}px;${o.rot ? `rotate:${o.rot}deg;` : ""}" overflow="visible">${g}</svg>`);
  if (!o.silent) cues.push({ t: o.t, d, k: o.k || "pencil" });
  return id;
}
const arrow = (x1, y1, x2, y2, bend = 0.2) => {
  const mx = (x1 + x2) / 2 - (y2 - y1) * bend, my = (y1 + y2) / 2 + (x2 - x1) * bend;
  const ang = Math.atan2(y2 - my, x2 - mx), L = 26;
  const h1 = [x2 - L * Math.cos(ang - 0.45), y2 - L * Math.sin(ang - 0.45)], h2 = [x2 - L * Math.cos(ang + 0.45), y2 - L * Math.sin(ang + 0.45)];
  return [`M${x1} ${y1} Q${f1(mx)} ${f1(my)} ${x2} ${y2}`, `M${f1(h1[0])} ${f1(h1[1])} L${x2} ${y2} L${f1(h2[0])} ${f1(h2[1])}`];
};
const ICON = {
  phone: (w, h) => [...R("path", roundRect(4, 4, w - 8, h - 8, 38), {}), ...R("path", roundRect(26, 70, w - 52, h - 160, 8), { roughness: 0.8 }), `M${w / 2 - 40} 40 L${w / 2 + 40} 40`, ...R("circle", w / 2, h - 46, 46, { roughness: 0.6 })],
  bubble: (w, h) => [`M18 0 L${w - 18} 0 Q${w} 0 ${w} 18 L${w} ${h - 18} Q${w} ${h} ${w - 18} ${h} L60 ${h} L22 ${h + 34} L34 ${h} L18 ${h} Q0 ${h} 0 ${h - 18} L0 18 Q0 0 18 0 Z`],
  parcel: () => [...R("rectangle", 10, 40, 110, 80, {}), "M10 40 L40 12 L150 12 L120 40", "M150 12 L150 92 L120 120", "M65 40 L95 12", "M58 40 L58 120"],
  house: () => [...R("linearPath", [[0, 64], [70, 4], [140, 64]], {}), ...R("rectangle", 16, 60, 108, 82, {}), ...R("rectangle", 56, 94, 30, 48, { roughness: 0.6 }), ...R("rectangle", 26, 76, 22, 20, { roughness: 0.6 })],
  money: () => [...R("rectangle", 30, 0, 190, 96, {}), ...R("rectangle", 0, 24, 190, 96, {}), ...R("circle", 95, 72, 44, {}), "M18 40 L50 40", "M140 104 L172 104"],
  hood: () => [...R("path", "M100 16 C46 16 30 72 34 122 C36 152 30 176 18 202 L182 202 C170 176 164 152 166 122 C170 72 154 16 100 16 Z", {}),
    ...R("ellipse", 100, 118, 108, 150, { fill: INK, fillStyle: "hachure", hachureGap: 7, hachureAngle: -41 }),
    ...R("path", "M18 202 C8 220 2 240 0 262 L200 262 C198 240 192 220 182 202", {})],
  pointer: () => [...R("path", "M0 0 L0 78 L20 60 L35 94 L49 88 L34 55 L60 55 Z", { roughness: 0.7 })],
  ripple: () => [...R("arc", 0, 0, 70, 70, -2.4, -0.6, false, { roughness: 0.6 }), ...R("arc", 0, 0, 120, 120, -2.3, -0.7, false, { roughness: 0.6 })],
  book: () => [...R("path", "M0 40 Q90 0 180 40 Q270 0 360 40 L360 200 Q270 160 180 200 Q90 160 0 200 Z", {}), "M180 40 L180 200", "M30 70 Q90 46 150 70", "M30 100 Q90 76 150 100", "M210 70 Q270 46 330 70", "M210 100 Q270 76 330 100"],
  scarf: () => [...R("polygon", [[0, 0], [300, 0], [150, 210]], {}), "M40 0 L150 160 L260 0", "M80 0 L150 110 L220 0", ...R("ellipse", 150, 62, 54, 44, {})],
  envelope: () => [...R("rectangle", 0, 0, 230, 150, {}), "M0 0 L115 86 L230 0", "M0 150 L84 66", "M230 150 L146 66"],
  warn: () => [...R("polygon", [[34, 0], [70, 62], [0, 62]], {}), "M35 18 L35 40", "M35 50 L35 52"],
  check: () => ["M0 34 Q14 44 24 62 Q46 18 84 0"],
  cross: () => ["M0 0 Q36 30 70 70", "M70 0 Q30 34 0 70"],
  figure: () => [...R("circle", 50, 30, 46, {}), "M50 54 L50 120", "M50 72 L18 104", "M50 72 L84 100", "M50 120 L24 172", "M50 120 L78 172"],
};
// ---------- layer helpers ----------
function push(layer, html) { if (layer === "world") world.push(html); else (fgParts[layer] ||= []).push(html); }
function card(layer, o) { // torn paper card that slides in
  const id = o.id || nid("cd"), tex = o.tex || "card";
  push(layer, `<div id="${id}" class="card" style="left:${o.x}px;top:${o.y}px;width:${o.w}px;height:${o.h}px"><div class="paper ${tex}" style="clip-path:${tornPts(14, o.amp || 2.2, ++seed)}"></div>${o.tape ? `<div class="tape" style="left:${o.w / 2 - 70}px;top:-22px;rotate:${o.tape}deg"></div>` : ""}</div>`);
  const dx = o.from === "l" ? -700 : o.from === "r" ? 700 : 0, dy = o.from === "b" ? 900 : o.from === "t" ? -700 : 0;
  tl.push(`tl.fromTo("#${id}",{x:${dx},y:${dy},rotation:${(o.rot || 0) + (dx ? 8 : -6)},opacity:0},{x:0,y:0,rotation:${o.rot || 0},opacity:1,duration:0.5,ease:"power3.out"},${o.t});`);
  cues.push({ t: o.t, d: 0.5, k: "slide" });
  return id;
}
function panel(layer, o) { // real footage inside a torn paper frame (supporting media)
  const id = o.id || nid("pn"), rate = o.rate || 1;
  push(layer, `<div id="${id}" class="card" style="left:${o.x}px;top:${o.y}px;width:${o.w}px;height:${o.h}px"><div class="paper card" style="inset:-18px;clip-path:${tornPts(12, 3, ++seed)}"></div><div class="vclip" style="clip-path:${tornPts(12, 1.6, ++seed)}"><img src="${o.poster}" alt=""><video id="${id}v" class="clip" src="${o.src}" data-start="${o.t}" data-duration="${f1(o.len / rate)}" data-playback-rate="${rate}" muted playsinline></video></div>${o.tape ? `<div class="tape" style="left:${o.w / 2 - 70}px;top:-30px;rotate:${o.tape}deg"></div>` : ""}</div>`);
  tl.push(`tl.fromTo("#${id}",{x:${o.dx ?? 0},y:${o.dy ?? 900},rotation:${(o.rot || 0) - 9},opacity:0},{x:0,y:0,rotation:${o.rot || 0},opacity:1,duration:0.6,ease:"power3.out"},${o.t});`);
  cues.push({ t: o.t, d: 0.6, k: "slide" });
  return id;
}
function stamp(layer, text, o) { // "ILUSTRASI" rubber stamp marking reconstructions
  const id = nid("st");
  push(layer, `<div id="${id}" class="stampw" style="left:${o.x}px;top:${o.y}px;rotate:${o.rot || -8}deg">`);
  const t = textStrokes(FONTS.read, text, o.size || 40);
  const w = t.width + 36, h = (o.size || 40) * 1.5;
  push(layer, `<svg class="ink" width="${f1(w)}" height="${f1(h)}" style="left:0;top:0" overflow="visible"><g stroke="${RED}" stroke-width="4.5" fill="none" stroke-linecap="round" opacity="0.88">${R("rectangle", 3, 3, w - 6, h - 6, { roughness: 1.6 }).map((d) => `<path d="${d}"/>`).join("")}</g><g transform="translate(18 ${f1(h * 0.68)})" stroke="${RED}" stroke-width="4.2" fill="none" stroke-linecap="round" opacity="0.9">${t.strokes.map((d) => `<path d="${d}"/>`).join("")}</g></svg></div>`);
  tl.push(`tl.fromTo("#${id}",{scale:1.8,opacity:0},{scale:1,opacity:1,duration:0.16,ease:"power4.in"},${o.t});`);
  cues.push({ t: o.t + 0.15, d: 0.3, k: "stamp" });
}
const groups = []; // fg scene groups with in/out
function group(id, tIn, tOut) { groups.push({ id, tIn, tOut }); return id; }

// ---------- interviewee (screen-space) states ----------
let iv = { x: 0, y: 0, s: 1, r: 0, torn: 0, o: 1 };
const FULLCLIP = tornPts(16, 0, 901, true), TORNCLIP = tornPts(16, 2.4, 901);
function faceXY(fx, fy, s, px = 540, py = 820, clamp = true) {
  let x = px - (540 + s * (fx * 1080 - 540)), y = py - (960 + s * (fy * 1920 - 960));
  if (clamp) { x = Math.max(540 - 540 * s, Math.min(540 * s - 540, x)); y = Math.max(960 - 960 * s, Math.min(960 * s - 960, y)); }
  return { x: f1(x), y: f1(y) };
}
function ivTo(t, dur, st, ease = "power3.inOut") {
  const n = Object.assign({}, iv, st);
  tl.push(`tl.fromTo("#ivWrap",{x:${iv.x},y:${iv.y},scale:${iv.s},rotation:${iv.r},opacity:${iv.o}},{x:${n.x},y:${n.y},scale:${n.s},rotation:${n.r},opacity:${n.o},duration:${dur},ease:"${ease}",immediateRender:false},${t});`);
  if (n.torn !== iv.torn) {
    tl.push(`tl.fromTo("#ivClip",{clipPath:"${iv.torn ? TORNCLIP : FULLCLIP}"},{clipPath:"${n.torn ? TORNCLIP : FULLCLIP}",duration:${dur},ease:"${ease}",immediateRender:false},${t});`);
    tl.push(`tl.fromTo("#ivPaper",{opacity:${iv.torn}},{opacity:${n.torn},duration:${Math.min(dur, 0.35)},ease:"none",immediateRender:false},${t + (n.torn ? dur * 0.4 : 0)});`);
  }
  if (dur >= 0.3 && (Math.abs(n.s - iv.s) > 0.25 || n.torn !== iv.torn)) cues.push({ t, d: dur, k: "slide" });
  iv = n;
}
const FULL = (fx, fy, s = 1, py = 820) => ({ ...faceXY(fx, fy, s, 540, py), s, r: 0, torn: 0, o: 1 });
const FRAME = (s, cx, cy, r) => ({ x: cx - 540, y: cy - 960, s, r, torn: 1, o: 1 });
// ---------- cutout states ----------
let cu = { x: 60, y: 1300, s: 1.9, o: 1 };
function cutTo(t, dur, st, ease = "power3.inOut") {
  const n = Object.assign({}, cu, st);
  tl.push(`tl.fromTo("#cutWrap",{x:${cu.x},y:${cu.y},scale:${cu.s},opacity:${cu.o}},{x:${n.x},y:${n.y},scale:${n.s},opacity:${n.o},duration:${dur},ease:"${ease}",immediateRender:false},${t});`);
  cu = n;
}
// ---------- camera over the board (pure function of time, evaluated at runtime) ----------
const cam = [{ t: 0, cx: 540, cy: 960, s: 1 }]; // keys: move to pose ending at t1
function camTo(t0, t1, c, r, s = 1, dx = 0, dy = 0) { cam.push({ t0, t1, cx: c * 1080 + 540 + dx, cy: r * 1920 + 960 + dy, s }); cues.push({ t: t0, d: t1 - t0, k: "whoosh" }); }
// ---------- tear transition (two paper halves close, then rip open) ----------
const tears = [];
function tear(t) { tears.push(t); cues.push({ t: t - 0.28, d: 0.25, k: "slide" }, { t: t + 0.03, d: 0.5, k: "tear" }); }

// =====================================================================
// SCENES (times = edited-audio output time, from .work/words_out.json)
// =====================================================================
// S0 HOOK 0–3.02  "…duit dia sebanyak RM600 lah."  (flash-forward of the consequence)
ivTo(0, 0.01, FULL(0.55, 0.57, 1.35, 760));
ivTo(0.01, 2.99, FULL(0.55, 0.57, 1.5, 760), "none");
group("gHook", 0.15, 3.05);
card("gHook", { x: 90, y: 985, w: 900, h: 250, tex: "kraft", t: 0.15, from: "l", rot: -2, tape: 4 });
hw("gHook", "RM600", { font: "read", size: 150, x: 300, y: 985, color: RED, sw: 11, t: 2.15, dur: 0.6 });
draw("gHook", [{ d: R("ellipse", 210, 95, 400, 170, { roughness: 1.6 }), c: RED, w: 7 }], { x: 330, y: 975, w: 420, h: 190, t: 2.72, dur: 0.32, k: "marker" });
hw("gHook", "Hilang kerana satu pautan?", { font: "felix", size: 54, x: 540, anchor: "c", y: 1150, t: 0.5, dur: 1.5 });
tear(3.02);

// S1 CONTEXT 3.02–11.18  presenter at the TIJ100 monument, camp clips
const z0 = Z(0, 0);
ivTo(3.05, 0.02, FRAME(0.47, 400, 905, -2.5));
hw("world", "Kem Jambori Pengakap", { font: "felix", size: 66, maxW: 520, x: z0.x + 130, y: z0.y + 300, t: 3.6, dur: 1.3 });
hw("world", "Terengganu", { font: "elfin", size: 46, x: z0.x + 140, y: z0.y + 380, color: PENCIL, t: 5.1, dur: 0.8 });
draw("world", [{ d: R("line", 0, 10, 470, 4, {}), c: RED, w: 5 }], { x: z0.x + 130, y: z0.y + 370, w: 480, h: 20, t: 4.9, dur: 0.3, k: "marker" });
panel("world", { x: z0.x + 680, y: z0.y + 470, w: 300, h: 400, src: "assets/media/ctx_gate_sdr.mp4", poster: "assets/img/ctx_gate_last.jpg", len: 2.6, rate: 0.5, t: 4.4, rot: 4, tape: -6, dx: 500, dy: 0 });
panel("world", { x: z0.x + 660, y: z0.y + 880, w: 320, h: 330, src: "assets/media/ctx_tents_sdr.mp4", poster: "assets/img/ctx_tents_last.jpg", len: 2.4, rate: 0.5, t: 6.6, rot: -3, tape: 5 });
draw("world", [{ d: arrow(170, 10, 20, 120, -0.25), c: PENCIL, w: 3 }], { x: z0.x + 600, y: z0.y + 400, w: 200, h: 140, t: 5.7, dur: 0.5 });
group("gQ", 8.1, 11.05);
card("gQ", { x: 110, y: 1085, w: 860, h: 165, tex: "card", t: 8.0, from: "b", rot: 1.5 });
hw("gQ", "Pernah jadi mangsa penipuan?", { font: "felix", size: 58, x: 540, anchor: "c", y: 1110, t: 8.3, dur: 1.5 });
draw("gQ", [{ d: R("line", 0, 8, 270, 12, {}), c: RED, w: 6 }], { x: 640, y: 1192, w: 280, h: 24, t: 9.9, dur: 0.35, k: "marker" });

// S2 11.18–23.37  at the booth: who and what
camTo(11.0, 11.9, 1, 0);
ivTo(11.1, 0.7, FULL(0.62, 0.6, 1.08, 760));
ivTo(11.8, 3.4, FULL(0.66, 0.6, 1.18, 760), "none");
const z1 = Z(1, 0);
panel("world", { x: z1.x + 110, y: z1.y + 330, w: 330, h: 430, src: "assets/media/ctx_crowd_sdr.mp4", poster: "assets/img/ctx_crowd_last.jpg", len: 2.6, rate: 0.5, t: 15.3, rot: -4, tape: 3, dx: -500, dy: 0 });
panel("world", { x: z1.x + 130, y: z1.y + 800, w: 300, h: 380, src: "assets/media/ctx_stalls_sdr.mp4", poster: "assets/img/ctx_stalls_last.jpg", len: 3.0, rate: 0.5, t: 16.4, rot: 3, tape: -4 });
ivTo(15.2, 0.8, FRAME(0.5, 720, 860, 2.5));
hw("world", "Kisah daripada seorang guru", { font: "elfin", size: 44, x: z1.x + 470, y: z1.y + 300, color: PENCIL, t: 17.5, dur: 1.4, maxW: 520 });
draw("world", [{ d: arrow(100, 0, 140, 110, 0.3), c: PENCIL, w: 3 }], { x: z1.x + 640, y: z1.y + 350, w: 200, h: 130, t: 18.9, dur: 0.4 });
hw("world", "Isu: penipuan dalam talian", { font: "felix", size: 50, x: z1.x + 130, y: z1.y + 1200, t: 20.3, dur: 1.4, maxW: 800 });
draw("world", [{ d: R("ellipse", 175, 34, 350, 74, { roughness: 1.4 }), c: RED, w: 5 }], { x: z1.x + 230, y: z1.y + 1195, w: 360, h: 80, t: 21.6, dur: 0.4, k: "marker" });
ivTo(22.2, 1.15, FULL(0.7, 0.55, 1.0, 760));

// S3 23.37–34.07  the teacher: it was her friend; not Pos Laju but a scammer
camTo(23.4, 24.2, 2, 0);
ivTo(23.37, 3.45, FULL(0.67, 0.51, 1.28, 700), "sine.inOut");
const z2 = Z(2, 0);
ivTo(26.85, 0.75, FRAME(0.46, 390, 720, -2));
card("world", { x: z2.x + 640, y: z2.y + 330, w: 350, h: 520, tex: "card", t: 27.0, from: "r", rot: 2.5, tape: -3 });
hw("world", "Mangsa:", { font: "felix", size: 56, x: z2.x + 680, y: z2.y + 360, t: 27.3, dur: 0.7 });
hw("world", "kawan cikgu", { font: "elfin", size: 48, x: z2.x + 680, y: z2.y + 440, color: PENCIL, t: 28.0, dur: 0.9 });
draw("world", [{ d: ICON.figure(), c: INK, w: 3.5 }], { x: z2.x + 760, y: z2.y + 560, w: 100, h: 180, t: 28.6, dur: 0.9 });
hw("world", "Pos Laju?", { font: "felix", size: 62, x: z2.x + 140, y: z2.y + 1130, t: 30.1, dur: 0.9 });
draw("world", [{ d: R("line", 0, 30, 300, 14, {}), c: RED, w: 8 }], { x: z2.x + 140, y: z2.y + 1150, w: 310, h: 50, t: 31.2, dur: 0.35, k: "marker" });
draw("world", [{ d: arrow(0, 40, 110, 40, -0.15), c: INK, w: 3.5 }], { x: z2.x + 470, y: z2.y + 1140, w: 120, h: 80, t: 32.2, dur: 0.3 });
hw("world", "penipu menyamar", { font: "felix", size: 56, x: z2.x + 600, y: z2.y + 1130, color: RED, t: 32.4, dur: 1.2, maxW: 400 });

// S4 34.07–46.5  "Bagaimana Semuanya Bermula" — cutout over the paper board
camTo(33.75, 34.6, 0, 1);
ivTo(33.7, 0.45, { ...FRAME(0.3, 300, 760, -12), o: 0 }, "power2.in");
cutTo(34.07, 0.01, { x: 60, y: 1300, s: 1.9, o: 1 });
cutTo(34.08, 0.65, { x: 60, y: -390, s: 1.9 }, "power3.out");
const z3 = Z(0, 1);
hw("world", "Bagaimana Semuanya Bermula", { font: "felix", size: 62, x: z3.x + 540, anchor: "c", y: z3.y + 300, t: 34.4, dur: 1.5 });
draw("world", [{ d: R("line", 0, 10, 600, 6, {}), c: RED, w: 6 }], { x: z3.x + 240, y: z3.y + 382, w: 610, h: 20, t: 35.9, dur: 0.35, k: "marker" });
draw("world", [{ d: ICON.book(), c: INK, w: 3.6 }], { x: z3.x + 130, y: z3.y + 450, w: 360, h: 210, t: 37.6, dur: 1.0, rot: -4 });
hw("world", "Ketika belajar di IPG", { font: "elfin", size: 46, x: z3.x + 520, y: z3.y + 500, color: PENCIL, t: 38.7, dur: 1.1, maxW: 420 });
draw("world", [{ d: [ "M0 0 L0 150", ...R("circle", 0, 0, 16, { fill: RED, fillStyle: "solid" }), ...R("circle", 0, 150, 16, {}) ], c: BROWN, w: 3 }], { x: z3.x + 530, y: z3.y + 590, w: 20, h: 160, t: 40.4, dur: 0.6 });
draw("world", [{ d: ICON.scarf(), c: INK, w: 3.4 }], { x: z3.x + 170, y: z3.y + 690, w: 300, h: 215, t: 41.6, dur: 0.9, rot: 3 });
hw("world", "Kursus unit beruniform", { font: "elfin", size: 46, x: z3.x + 560, y: z3.y + 720, color: PENCIL, t: 42.6, dur: 1.2, maxW: 420 });
camTo(44.2, 46.2, 0, 1, 1.06, 0, -40);

// S5 46.5–57.6  "Perangkap Penipu" — the fake parcel-link message (ILLUSTRATION)
camTo(46.2, 47.0, 1, 1);
cutTo(46.2, 0.8, { x: -380, y: -390 });
const z4 = Z(1, 1);
hw("world", "Perangkap Penipu", { font: "felix", size: 70, x: z4.x + 540, anchor: "c", y: z4.y + 290, t: 46.9, dur: 1.0 });
draw("world", [{ d: R("line", 0, 8, 520, 14, {}), c: RED, w: 6 }], { x: z4.x + 280, y: z4.y + 378, w: 530, h: 26, t: 47.9, dur: 0.3, k: "marker" });
card("world", { x: z4.x + 540, y: z4.y + 420, w: 420, h: 780, tex: "card", t: 46.8, from: "r", rot: 1.5, amp: 1.6 });
draw("world", [{ d: ICON.phone(380, 700), c: INK, w: 4 }], { x: z4.x + 560, y: z4.y + 450, w: 380, h: 700, t: 47.2, dur: 1.2 });
draw("world", [{ d: ICON.bubble(296, 330), c: INK, w: 3 }], { x: z4.x + 602, y: z4.y + 545, w: 296, h: 370, t: 48.6, dur: 0.7 });
stamp("world", "ILUSTRASI", { x: z4.x + 600, y: z4.y + 1150, size: 40, t: 49.4, rot: -7 });
hw("world", "Pos Laju (palsu)", { font: "elfin", size: 36, x: z4.x + 620, y: z4.y + 555, color: RED, t: 50.4, dur: 1.0, maxW: 260 });
hw("world", "Kad BSMM anda", { font: "read", size: 38, x: z4.x + 622, y: z4.y + 625, t: 53.3, dur: 0.9, maxW: 256 });
hw("world", "akan dipos ke", { font: "read", size: 38, x: z4.x + 622, y: z4.y + 680, t: 54.3, dur: 0.8, maxW: 256 });
hw("world", "rumah anda.", { font: "read", size: 38, x: z4.x + 622, y: z4.y + 735, t: 55.2, dur: 0.6, maxW: 256 });
hw("world", "[pautan]", { font: "read", size: 40, x: z4.x + 640, y: z4.y + 805, color: "#2b4f8c", t: 51.0, dur: 0.6 });
draw("world", [{ d: R("line", 0, 4, 160, 4, { roughness: 0.6 }), c: "#2b4f8c", w: 3 }], { x: z4.x + 650, y: z4.y + 868, w: 170, h: 10, t: 51.6, dur: 0.2, silent: true });
draw("world", [{ d: ICON.parcel(), c: INK, w: 3.2 }], { x: z4.x + 150, y: z4.y + 560, w: 160, h: 130, t: 55.8, dur: 0.6 });
draw("world", [{ d: arrow(10, 20, 90, 140, 0.2), c: PENCIL, w: 3 }], { x: z4.x + 260, y: z4.y + 600, w: 190, h: 160, t: 56.4, dur: 0.3 });
draw("world", [{ d: ICON.house(), c: INK, w: 3.2 }], { x: z4.x + 350, y: z4.y + 730, w: 150, h: 150, t: 56.7, dur: 0.6 });
draw("world", [{ d: arrow(0, 0, -150, -70, 0.25), c: PENCIL, w: 3 }], { x: z4.x + 600, y: z4.y + 500, w: 10, h: 10, t: 55.6, dur: 0.3 });
// S6 57.6–75.2  the click, the payment request, warning signs
group("gTap", 57.7, 62.3);
hw("gTap", "tak sedar...", { font: "elfin", size: 50, x: 140, y: 420, color: PENCIL, t: 57.9, dur: 1.0 });
draw("gTap", [{ d: ICON.pointer(), c: INK, w: 3.5 }], { x: 720, y: 830, w: 60, h: 95, t: 60.9, dur: 0.3 });
draw("gTap", [{ d: ICON.ripple(), c: RED, w: 3.5 }], { x: 722, y: 830, w: 10, h: 10, t: 61.2, dur: 0.25, k: "tap" });
draw("gTap", [{ d: R("ellipse", 100, 40, 200, 80, { roughness: 1.5 }), c: RED, w: 6 }], { x: 630, y: 790, w: 200, h: 80, t: 61.5, dur: 0.35, k: "marker" });
camTo(62.2, 63.0, 2, 1);
cutTo(62.2, 0.8, { x: 120, y: -390 });
const z5 = Z(2, 1);
hw("world", "Tanda-Tanda Penipuan", { font: "felix", size: 66, x: z5.x + 540, anchor: "c", y: z5.y + 290, t: 62.9, dur: 1.1 });
draw("world", [{ d: R("line", 0, 6, 560, 12, {}), c: RED, w: 6 }], { x: z5.x + 260, y: z5.y + 374, w: 570, h: 26, t: 64.0, dur: 0.3, k: "marker" });
draw("world", [{ d: ICON.warn(), c: RED, w: 4.5 }], { x: z5.x + 130, y: z5.y + 430, w: 70, h: 64, t: 63.2, dur: 0.4, k: "marker" });
hw("world", "Pautan tidak dikenali", { font: "felix", size: 46, x: z5.x + 215, y: z5.y + 425, t: 63.5, dur: 1.1, maxW: 560 });
draw("world", [{ d: ICON.money(), c: GREEN, w: 3.4 }], { x: z5.x + 140, y: z5.y + 600, w: 220, h: 130, t: 63.8, dur: 0.8, rot: -5 });
draw("world", [{ d: arrow(0, 60, 190, 60, -0.18), c: INK, w: 4 }], { x: z5.x + 380, y: z5.y + 620, w: 200, h: 100, t: 64.7, dur: 0.4 });
draw("world", [{ d: ICON.hood(), c: INK, w: 3.4 }], { x: z5.x + 600, y: z5.y + 520, w: 200, h: 264, t: 64.9, dur: 1.1 });
hw("world", "penipu", { font: "felix", size: 52, x: z5.x + 700, anchor: "c", y: z5.y + 790, color: RED, t: 65.9, dur: 0.6 });
draw("world", [{ d: ICON.warn(), c: RED, w: 4.5 }], { x: z5.x + 130, y: z5.y + 780, w: 70, h: 64, t: 66.4, dur: 0.4, k: "marker" });
hw("world", "Diminta bayar dahulu", { font: "felix", size: 46, x: z5.x + 215, y: z5.y + 775, t: 66.7, dur: 1.1, maxW: 400 });
hw("world", "tanpa berfikir...", { font: "elfin", size: 44, x: z5.x + 560, y: z5.y + 445, color: PENCIL, t: 68.5, dur: 1.1, maxW: 380 });
camTo(70.6, 71.6, 2, 1, 1.2, -60, 0);
cutTo(70.6, 1.0, { x: 240, y: -290 });
draw("world", [{ d: arrow(0, 40, 190, 40, -0.25), c: RED, w: 6 }], { x: z5.x + 380, y: z5.y + 590, w: 200, h: 80, t: 71.0, dur: 0.45, k: "marker" });
hw("world", "pindahan wang", { font: "elfin", size: 38, x: z5.x + 370, y: z5.y + 545, color: RED, t: 71.4, dur: 0.9, maxW: 240 });
// S7 75.2–78.24  the loss — slow, the face carries it
tear(75.2);
camTo(74.9, 75.15, 0, 2);
cutTo(75.18, 0.04, { o: 0 });
ivTo(75.17, 0.03, FULL(0.5, 0.6, 1.3, 760));
ivTo(75.2, 3.0, FULL(0.5, 0.6, 1.45, 760), "sine.inOut");
group("gLoss", 77.3, 78.15);
hw("gLoss", "RM600", { font: "read", size: 120, x: 540, anchor: "c", y: 1060, color: RED, sw: 9, t: 77.4, dur: 0.55 });
draw("gLoss", [{ d: [...R("line", 0, 6, 330, 2, {}), ...R("line", 10, 26, 320, 22, {})], c: RED, w: 6 }], { x: 375, y: 1200, w: 340, h: 34, t: 77.95, dur: 0.25, k: "marker" });

// S8 78.24–97.54  lessons
const z6 = Z(0, 2), z7 = Z(1, 2);
ivTo(78.2, 0.7, FRAME(0.46, 680, 860, 2.5));
hw("world", "Ambil Iktibar", { font: "felix", size: 84, x: z6.x + 130, y: z6.y + 290, t: 78.6, dur: 1.1 });
draw("world", [{ d: R("line", 0, 8, 470, 4, {}), c: RED, w: 7 }], { x: z6.x + 130, y: z6.y + 395, w: 480, h: 20, t: 79.8, dur: 0.3, k: "marker" });
draw("world", [{ d: ICON.figure(), c: PENCIL, w: 3 }], { x: z6.x + 150, y: z6.y + 560, w: 100, h: 180, t: 79.0, dur: 0.8 });
ivTo(80.55, 0.6, FULL(0.6, 0.54, 1.3, 700));
group("gStop", 82.1, 85.35);
card("gStop", { x: 140, y: 1050, w: 800, h: 170, tex: "kraft", t: 82.0, from: "b", rot: -1.5, tape: 3 });
hw("gStop", "Berhenti dan Fikir", { font: "felix", size: 70, x: 540, anchor: "c", y: 1075, t: 82.3, dur: 1.2 });
camTo(85.2, 85.9, 1, 2);
ivTo(85.35, 0.75, FRAME(0.5, 720, 820, 2));
draw("world", [{ d: ICON.envelope(), c: INK, w: 3.4 }], { x: z7.x + 140, y: z7.y + 330, w: 230, h: 150, t: 85.8, dur: 0.8, rot: -4 });
hw("world", "?", { font: "felix", size: 110, x: z7.x + 390, y: z7.y + 320, color: RED, t: 86.4, dur: 0.4 });
hw("world", "Mesej", { font: "felix", size: 50, x: z7.x + 140, y: z7.y + 510, t: 86.9, dur: 0.5 });
hw("world", "mencurigakan", { font: "felix", size: 50, x: z7.x + 140, y: z7.y + 575, t: 87.3, dur: 0.9, maxW: 330 });
draw("world", [{ d: ICON.cross(), c: RED, w: 7 }], { x: z7.x + 140, y: z7.y + 700, w: 70, h: 70, t: 89.3, dur: 0.35, k: "marker" });
hw("world", "Jangan terus", { font: "felix", size: 50, x: z7.x + 140, y: z7.y + 790, t: 89.6, dur: 0.7, maxW: 330 });
hw("world", "tekan pautan", { font: "felix", size: 50, x: z7.x + 140, y: z7.y + 855, t: 90.3, dur: 0.8, maxW: 330 });
ivTo(91.45, 0.7, FULL(0.58, 0.55, 1.25, 680));
group("gCheck", 92.6, 97.45);
card("gCheck", { x: 110, y: 985, w: 860, h: 270, tex: "card", t: 92.5, from: "b", rot: 1, tape: -3 });
draw("gCheck", [{ d: ICON.check(), c: GREEN, w: 8 }], { x: 150, y: 1015, w: 90, h: 70, t: 92.8, dur: 0.3, k: "marker" });
hw("gCheck", "Semak dahulu, pastikan sahih", { font: "felix", size: 52, x: 250, y: 1005, t: 93.0, dur: 1.6, maxW: 690 });
draw("gCheck", [{ d: R("line", 0, 6, 190, 10, {}), c: RED, w: 6 }], { x: 740, y: 1080, w: 200, h: 20, t: 95.3, dur: 0.3, k: "marker" });
hw("gCheck", "Sahkan melalui saluran rasmi", { font: "elfin", size: 44, x: 540, anchor: "c", y: 1135, color: PENCIL, t: 95.7, dur: 1.4, maxW: 760 });

// S9 97.54–105  closing: the whole board, red string, final message
ivTo(97.45, 0.55, { ...FRAME(0.2, 540, 1500, 14), o: 0 }, "power2.in");
camTo(97.6, 99.8, 1, 1, 0.3333);
const pins = [[540, 640], [1620, 980], [2700, 980], [2600, 2500], [1620, 2600], [560, 2480], [420, 4380], [1500, 4300], [2700, 4560]];
const sd = pins.slice(1).map(([x, y], i) => { const [px, py] = pins[i]; return `M${px} ${py} Q${(px + x) / 2} ${Math.max(py, y) + 120} ${x} ${y}`; });
draw("world", [{ d: sd, c: RED, w: 9, op: 0.9 }, { d: pins.flatMap(([x, y]) => R("circle", x, y, 34, { fill: RED, fillStyle: "solid", roughness: 0.4 })), c: "#7a1d1d", w: 5 }], { x: 0, y: 0, w: 3240, h: 5760, t: 98.0, dur: 1.8, k: "pencil" });
const z8 = Z(2, 2);
draw("world", [{ d: ICON.phone(260, 470), c: INK, w: 5 }], { x: z8.x + 140, y: z8.y + 520, w: 260, h: 470, t: 98.2, dur: 0.8, silent: true });
hw("world", "997", { font: "read", size: 150, x: z8.x + 450, y: z8.y + 620, color: RED, sw: 11, t: 98.6, dur: 0.7 });
group("gEnd", 99.5, 999);
card("gEnd", { x: 90, y: 520, w: 900, h: 700, tex: "card", t: 99.5, from: "b", rot: -1.5, tape: 2, amp: 1.6 });
hw("gEnd", "Jangan Jadi", { font: "felix", size: 92, x: 540, anchor: "c", y: 590, t: 99.9, dur: 0.9 });
hw("gEnd", "Mangsa Seterusnya", { font: "felix", size: 92, x: 540, anchor: "c", y: 705, t: 100.8, dur: 1.2, maxW: 800 });
draw("gEnd", [{ d: R("line", 0, 10, 640, 4, {}), c: RED, w: 8 }], { x: 220, y: 830, w: 650, h: 20, t: 102.0, dur: 0.35, k: "marker" });
hw("gEnd", "Kena tipu? Hubungi NSRC 997", { font: "felix", size: 52, x: 540, anchor: "c", y: 900, color: RED, t: 102.3, dur: 1.3, maxW: 780 });
hw("gEnd", "Kongsi video ini dengan keluarga", { font: "elfin", size: 44, x: 540, anchor: "c", y: 1020, color: PENCIL, t: 103.5, dur: 1.2, maxW: 760 });

// ---------- faint background sketches (layer 2 texture on the board) ----------
const bg = [];
for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) {
  const o = Z(c, r), rr = prng(100 + c * 3 + r);
  for (let k = 0; k < 6; k++) bg.push(`M${f1(o.x + 60 + rr() * 960)} ${f1(o.y + 1300 + k * 70)} l${f1(240 + rr() * 300)} ${f1(rr() * 6 - 3)}`);
  bg.push(...R("circle", o.x + 120 + rr() * 840, o.y + 1500 + rr() * 300, 160 + rr() * 60, { roughness: 2 }));
}
const bgSvg = `<svg class="ink" width="3240" height="5760" style="left:0;top:0;opacity:.16"><g stroke="${BROWN}" stroke-width="3" fill="none">${bg.map((d) => `<path d="${d}"/>`).join("")}</g></svg>`;

// =====================================================================
// HTML
// =====================================================================
const fgHtml = Object.entries(fgParts).map(([g, items]) => `<div id="${g}" class="grp">${items.join("\n")}</div>`).join("\n");
for (const g of groups) {
  tl.push(`tl.set("#${g.id}",{opacity:0},0);tl.fromTo("#${g.id}",{opacity:0},{opacity:1,duration:0.01,immediateRender:false},${g.tIn - 0.05});`);
  if (g.tOut < DUR) tl.push(`tl.fromTo("#${g.id}",{opacity:1},{opacity:0,duration:0.3,ease:"power1.in",immediateRender:false},${g.tOut - 0.3});`);
}
const tearPoly = (() => { const r = prng(55), pts = []; for (let i = 0; i <= 24; i++) { const y = (100 * i) / 24; pts.push([54 - (8 * i) / 24 + (r() - 0.5) * 5, y]); } return pts; })();
const tearA = "polygon(0% 0%," + tearPoly.map(([x, y]) => `${x.toFixed(2)}% ${y.toFixed(2)}%`).join(",") + ",0% 100%)";
const tearB = "polygon(100% 0%," + tearPoly.map(([x, y]) => `${(x - 1.2).toFixed(2)}% ${y.toFixed(2)}%`).join(",") + ",100% 100%)";
tl.push(`tl.set("#tearA",{xPercent:-110},0);tl.set("#tearB",{xPercent:110},0);`);
for (const t of tears) tl.push(
  `tl.fromTo("#tearA",{xPercent:-110,rotation:0},{xPercent:0,rotation:0,duration:0.26,ease:"power2.in",immediateRender:false},${t - 0.28});`,
  `tl.fromTo("#tearB",{xPercent:110,rotation:0},{xPercent:0,rotation:0,duration:0.26,ease:"power2.in",immediateRender:false},${t - 0.28});`,
  `tl.fromTo("#tearA",{xPercent:0,rotation:0},{xPercent:-115,rotation:-7,duration:0.55,ease:"power3.in",immediateRender:false},${t + 0.03});`,
  `tl.fromTo("#tearB",{xPercent:0,rotation:0},{xPercent:115,rotation:6,duration:0.55,ease:"power3.in",immediateRender:false},${t + 0.03});`);
tl.push(`tl.fromTo("#cutWrap",{opacity:0},{opacity:0,duration:0.01},0);`);
tl.push(`tl.fromTo("#ivPaper",{opacity:0},{opacity:0,duration:0.01},0);`);

const html = `<!doctype html>
<html lang="ms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Jangan Jadi Mangsa Seterusnya</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>
  html,body{margin:0;padding:0;background:#E6C36A;}
  #root{position:relative;width:1080px;height:1920px;overflow:hidden;}
  #base{position:absolute;inset:0;background:#E6C36A url(assets/img/screen.jpg) center/cover;}
  #world{position:absolute;left:0;top:0;width:3240px;height:5760px;transform-origin:0 0;background:url(assets/img/board.jpg) 0 0/3240px 5760px;}
  .ink{position:absolute;overflow:visible;pointer-events:none;}
  .card{position:absolute;filter:drop-shadow(0 14px 16px rgba(50,30,5,.38));}
  .paper{position:absolute;inset:0;background-size:cover;}
  .paper.card{background-image:url(assets/img/card.jpg);}
  .paper.kraft{background-image:url(assets/img/kraft.jpg);}
  .tape{position:absolute;width:140px;height:44px;background:rgba(244,236,214,.62);box-shadow:0 1px 3px rgba(0,0,0,.12);}
  .vclip{position:absolute;inset:0;overflow:hidden;background:#2a2418;}
  .vclip img,.vclip video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}
  .stampw{position:absolute;}
  #three{position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;}
  #ivWrap{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 50%;filter:drop-shadow(0 22px 26px rgba(45,28,6,.5));}
  #ivPaper{position:absolute;inset:-44px;background:url(assets/img/card.jpg) center/cover;clip-path:${tornPts(16, 1.6, 77)};}
  #ivClip{position:absolute;inset:0;overflow:hidden;clip-path:${FULLCLIP};}
  #ivv{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;}
  #cutWrap{position:absolute;left:0;top:0;width:720px;height:1280px;transform-origin:0 0;filter:drop-shadow(10px 18px 14px rgba(45,28,6,.45));}
  #cutv{position:absolute;inset:0;width:720px;height:1280px;clip-path:inset(0 21% 0 0);}
  #gLoss svg{filter:drop-shadow(0 3px 4px rgba(0,0,0,.55));}
  .grp{position:absolute;inset:0;}
  #tearA,#tearB{position:absolute;inset:0;background:url(assets/img/screen.jpg) center/cover;filter:drop-shadow(0 0 18px rgba(40,25,5,.6));}
  #tearA{clip-path:${tearA};} #tearB{clip-path:${tearB};background-image:url(assets/img/kraft.jpg);}
  #grain{position:absolute;inset:0;background:url(assets/img/grain.png) 0 0/540px 960px repeat;opacity:.55;mix-blend-mode:overlay;}
  #vig{position:absolute;inset:0;background:url(assets/img/vignette.png) center/100% 100%;}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="1080" data-height="1920" data-fps="30">
  <div id="base"></div>
  <!-- L1 paper board + L2 sketches + L3 supporting footage (moves with the camera) -->
  <div id="world" data-layout-ignore>
    ${bgSvg}
    ${world.join("\n    ")}
  </div>
  <!-- floating paper scraps (Three.js depth/parallax layer) -->
  <canvas id="three" width="1080" height="1920" data-layout-ignore></canvas>
  <!-- L4 the original interviewee: framed / full -->
  <div id="ivWrap" data-layout-ignore>
    <div id="ivPaper"></div>
    <div id="ivClip"><video id="ivv" class="clip" src="assets/media/interview_sdr.mp4" data-start="0" data-duration="${IV_END}" muted playsinline></video></div>
  </div>
  <!-- L4 the original interviewee: background-removed cutout (story section) -->
  <div id="cutWrap" data-layout-ignore><video id="cutv" class="clip" src="assets/media/story_cut.webm" data-start="${STORY_A}" data-duration="${f1(STORY_B - STORY_A)}" muted playsinline></video></div>
  <!-- L5 foreground annotations -->
  <div id="fg" data-layout-ignore>
${fgHtml}
  </div>
  <div id="tearA" data-layout-ignore></div><div id="tearB" data-layout-ignore></div>
  <div id="grain" data-layout-ignore></div><div id="vig" data-layout-ignore></div>
  <audio id="mix" src="assets/media/mix.wav" data-start="0" data-duration="${DUR}" data-volume="1"></audio>
</div>
<script>
  window.__timelines = window.__timelines || {};
  const tl = gsap.timeline({ paused: true });
  // stroke-by-stroke drawing: every path is revealed along its own length, in pen order
  document.querySelectorAll("[data-draw]").forEach((g) => {
    const t0 = +g.dataset.t, dur = +g.dataset.d, ps = [...g.querySelectorAll("path.s")];
    const L = ps.map((p) => p.getTotalLength() + 1), LIFT = 18;
    const tot = L.reduce((a, b) => a + b + LIFT, 0) || 1; let acc = 0;
    ps.forEach((p, i) => {
      p.style.strokeDasharray = L[i] + " " + (L[i] + 2); const st = t0 + (dur * acc) / tot;
      tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: 0.001, ease: "none" }, st);
      tl.fromTo(p, { strokeDashoffset: L[i] }, { strokeDashoffset: 0, duration: Math.max(0.01, (dur * L[i]) / tot), ease: "none" }, st);
      acc += L[i] + LIFT;
    });
  });
  ${tl.join("\n  ")}
  tl.to({}, { duration: ${DUR} }, 0);
  window.__timelines["main"] = tl;
</script>
<script type="module">
  import * as THREE from "./assets/vendor/three.module.min.js";
  // camera over the board: a pure function of time
  const CAM = ${JSON.stringify(cam)};
  const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  function camAt(t) {
    let p = { cx: CAM[0].cx, cy: CAM[0].cy, s: CAM[0].s };
    for (const k of CAM.slice(1)) {
      if (t >= k.t1) p = { cx: k.cx, cy: k.cy, s: k.s };
      else if (t > k.t0) { const e = ease((t - k.t0) / (k.t1 - k.t0)); p = { cx: p.cx + (k.cx - p.cx) * e, cy: p.cy + (k.cy - p.cy) * e, s: p.s + (k.s - p.s) * e }; break; }
      else break;
    }
    p.cx += 7 * Math.sin(t * 0.37); p.cy += 9 * Math.sin(t * 0.29 + 1.3); // handheld-like drift over the board
    return p;
  }
  const worldEl = document.getElementById("world"), grain = document.getElementById("grain");
  // Three.js: torn paper scraps floating between the board and the interviewee (parallax depth)
  const canvas = document.getElementById("three");
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 10, 6000);
  camera.position.set(0, 0, 2637); // 1920px tall frustum at z=0
  scene.add(new THREE.AmbientLight(0xffffff, 1.0));
  let s = 99; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const tex = new THREE.CanvasTexture((() => { const c = document.createElement("canvas"); c.width = 256; c.height = 256; return c; })());
  const scraps = [];
  const img = new Image(); img.src = "assets/img/card.jpg";
  const ready = img.decode().then(() => {
    for (let i = 0; i < 11; i++) {
      const c = document.createElement("canvas"); c.width = 256; c.height = 200; const g = c.getContext("2d");
      g.beginPath(); for (let k = 0; k <= 28; k++) { const a = (k / 28) * Math.PI * 2, r = 0.82 + rnd() * 0.18; g.lineTo(128 + Math.cos(a) * 118 * r, 100 + Math.sin(a) * 90 * r); } g.closePath(); g.clip();
      g.drawImage(img, rnd() * 600, rnd() * 900, 256, 200, 0, 0, 256, 200);
      if (i % 3 === 0) { g.strokeStyle = "rgba(37,34,29,.55)"; g.lineWidth = 3; for (let l = 0; l < 4; l++) { g.beginPath(); g.moveTo(40, 60 + l * 28); g.lineTo(200 - rnd() * 60, 60 + l * 28); g.stroke(); } }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.78), new THREE.MeshBasicMaterial({ map: t, transparent: true, side: THREE.DoubleSide }));
      const z = 200 + rnd() * 900, size = 70 + rnd() * 90;
      m.scale.set(size, size, 1);
      m.userData = { bx: rnd() * 2600, by: rnd() * 4200, z, par: 1.15 + z / 1600, rs: (rnd() - 0.5) * 0.6, ph: rnd() * 6 };
      scene.add(m); scraps.push(m);
    }
  });
  window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.three = ready;
  function renderAt(t) {
    const p = camAt(t);
    worldEl.style.transform = "translate(" + (540 - p.cx * p.s).toFixed(2) + "px," + (960 - p.cy * p.s).toFixed(2) + "px) scale(" + p.s.toFixed(5) + ")";
    const f = Math.round(t * 30); grain.style.backgroundPosition = ((f * 137) % 540) + "px " + ((f * 251) % 960) + "px";
    for (const m of scraps) {
      const u = m.userData, W = 1700, H = 2700;
      let x = ((u.bx - p.cx * u.par) % W + W) % W - W / 2, y = ((u.by - p.cy * u.par) % H + H) % H - H / 2;
      // keep scraps toward the frame edges so they never sit on faces or text
      x = x < 0 ? Math.min(x, -380) : Math.max(x, 380);
      m.position.set(x, -y, u.z);
      m.rotation.set(0.5 * Math.sin(t * 0.4 + u.ph), 0.6 * Math.sin(t * 0.3 + u.ph * 2), u.ph + t * u.rs);
    }
    renderer.render(scene, camera);
  }
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  ready.then(() => renderAt(0));
  renderAt(0);
</script>
</body>
</html>
`;
fs.writeFileSync("index.html", html);
cues.sort((a, b) => a.t - b.t);
fs.writeFileSync("assets/media/cues.json", JSON.stringify({ dur: DUR, cues, tears }, null, 0));
console.log("index.html written:", (html.length / 1024).toFixed(0), "KB; draws", (html.match(/data-draw/g) || []).length, "cues", cues.length);
