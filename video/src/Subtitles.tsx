import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import subs from "./subs.json";
import { C, FONT } from "./theme";

type Style = "hook" | "num" | "name" | "key" | "out";
// gradient + glow colour per scene type
const PAL: Record<Style, { grad: string; glow: string; hi: string }> = {
  hook: { grad: `linear-gradient(180deg, #FFFFFF 0%, ${C.blue} 55%, #0E8FE0 100%)`, glow: C.blue, hi: C.blue },
  out:  { grad: `linear-gradient(180deg, #FFFFFF 0%, ${C.blue} 55%, #0E8FE0 100%)`, glow: C.blue, hi: C.blue },
  num:  { grad: `linear-gradient(180deg, #FFE08A 0%, ${C.orange} 55%, #FF4D00 100%)`, glow: C.orange, hi: C.orange },
  key:  { grad: `linear-gradient(180deg, #FFE08A 0%, ${C.orange} 55%, #FF4D00 100%)`, glow: C.orange, hi: C.orange },
  name: { grad: `linear-gradient(180deg, #FFC2E3 0%, ${C.pink} 55%, #C2007A 100%)`, glow: C.pink, hi: C.pink },
};

const TOP = 1350;        // inside TikTok/Reels safe zone (bottom ~320px and right ~140px kept clear)
const MAX_W = 820;

export const Subtitles: React.FC<{ hideFrom: number; hideTo: number }> = ({ hideFrom, hideTo }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (frame >= hideFrom && frame < hideTo) return null;
  const p = subs.find((s) => t >= s.start && t < s.end);
  if (!p) return null;
  const pal = PAL[p.style as Style];
  const local = frame - Math.round(p.start * fps);
  const lineIn = spring({ frame: local, fps, durationInFrames: 8, config: { damping: 16, stiffness: 220 } });

  // join "-batu" style tokens to previous word
  const words: { t: string; s: number }[] = [];
  p.words.forEach((w) => (w.t.startsWith("-") && words.length ? (words[words.length - 1].t += w.t) : words.push({ ...w })));

  const big = p.big;
  const bigLocal = big ? frame - Math.round((p.bigAt as number) * fps) : -1;
  const bigPop = big && bigLocal >= 0 ? spring({ frame: bigLocal, fps, durationInFrames: 10, config: { damping: 8, stiffness: 200, mass: 0.6 } }) : 0;
  const bigSize = big ? Math.min(150, MAX_W / (big.length * 0.68)) : 0;
  const pulse = big ? 1 + 0.025 * Math.sin(bigLocal / fps * Math.PI * 2 * 1.2) : 1;
  const tilt = big ? interpolate(bigPop, [0, 1], [-6, -2]) : 0;

  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: TOP, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      {/* tier 1: small phrase, karaoke highlight */}
      <div style={{ maxWidth: MAX_W + 60, textAlign: "center", fontFamily: FONT, fontWeight: 800, fontSize: 44, lineHeight: 1.2,
        padding: "8px 22px", borderRadius: 18, background: "rgba(10,10,10,0.55)",
        transform: `translateY(${(1 - lineIn) * 20}px)`, opacity: lineIn }}>
        {words.map((w, i) => {
          const active = t >= w.s && (i === words.length - 1 || t < words[i + 1].s);
          const said = t >= w.s;
          const k = active ? spring({ frame: frame - Math.round(w.s * fps), fps, durationInFrames: 6, config: { damping: 12 } }) : 0;
          return (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", transformOrigin: "50% 70%", color: active ? pal.hi : said ? C.white : "rgba(255,255,255,0.75)",
              transform: `scale(${1 + 0.1 * k}) translateY(${-3 * k}px)`,
              textShadow: "0 0 3px #000, 0 3px 0 rgba(0,0,0,0.6), 0 6px 18px rgba(0,0,0,0.55)",
            }}>{w.t}</span>
          );
        })}
      </div>
      {/* tier 2: BIG keyword, gradient + glow */}
      {big && bigLocal >= 0 && (
        <div style={{ position: "relative", transform: `scale(${bigPop * pulse}) rotate(${tilt}deg)`, transformOrigin: "50% 60%" }}>
          <div style={{ position: "absolute", inset: 0, fontFamily: FONT, fontWeight: 900, fontSize: bigSize, letterSpacing: -2, whiteSpace: "nowrap",
            color: "transparent", WebkitTextStroke: `14px ${C.black}`, filter: `drop-shadow(0 0 18px ${pal.glow}) drop-shadow(0 0 36px ${pal.glow}aa)` }}>{big}</div>
          <div style={{ position: "relative", fontFamily: FONT, fontWeight: 900, fontSize: bigSize, letterSpacing: -2, whiteSpace: "nowrap",
            backgroundImage: pal.grad, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{big}</div>
        </div>
      )}
    </div>
  );
};
