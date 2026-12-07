import React from "react";
import { Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "./theme";

export type CardProps = {
  src: string;          // path under public/, e.g. "gambar/keluang-1.jpg"
  x: number;            // centre x (px)
  y: number;            // centre y (px)
  w: number;            // card width (px)
  h: number;            // card height (px)
  badge?: number;       // 1..5, shown on the top-right corner
  enter: number;        // frame the card starts popping in
  exit: number;         // frame the card is fully gone
  seed: string;         // seeds the random rotation / float phase
  z?: number;
  crop?: { zoom: number; x: number; y: number }; // zoom into the photo around focal point (x,y in %)
};

const POP = 0.3;   // s
const OUT = 0.25;  // s

export const Card: React.FC<CardProps> = ({ src, x, y, w, h, badge, enter, exit, seed, z = 1, crop = { zoom: 1, x: 50, y: 50 } }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < enter || frame >= exit) return null;

  const rot = interpolate(random(seed + "r"), [0, 1], [-8, 8]);
  const phase = random(seed + "p") * Math.PI * 2;
  const t = (frame - enter) / fps;

  // pop-in: spring with a little overshoot, settled in ~0.3 s
  const pop = spring({ frame: frame - enter, fps, durationInFrames: Math.round(POP * fps),
    config: { damping: 9, stiffness: 180, mass: 0.6 } });
  // exit: fade + scale down over the last 0.25 s
  const outStart = exit - Math.round(OUT * fps);
  const out = interpolate(frame, [outStart, exit], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const scale = pop * interpolate(out, [0, 1], [1, 0.75]);
  const opacity = Math.min(1, pop * 3) * (1 - out);
  // gentle float
  const fy = Math.sin(t * 2 * Math.PI / 3.2 + phase) * 10;
  const fx = Math.cos(t * 2 * Math.PI / 4.1 + phase) * 5;
  const fr = Math.sin(t * 2 * Math.PI / 3.7 + phase) * 1.2;

  const badgeSize = Math.max(56, Math.round(w * 0.2));
  return (
    <div style={{
      position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, zIndex: z,
      transform: `translate(${fx}px, ${fy}px) rotate(${rot + fr}deg) scale(${scale})`, opacity,
    }}>
      <div style={{
        width: "100%", height: "100%", borderRadius: 20, overflow: "hidden",
        border: `3px solid ${C.white}`, boxSizing: "border-box",
        boxShadow: "0 18px 40px rgba(0,0,0,0.35), 0 4px 12px rgba(0,0,0,0.25)", background: "#222",
      }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", display: "block",
          objectPosition: `${crop.x}% ${crop.y}%`, transform: `scale(${crop.zoom})`, transformOrigin: `${crop.x}% ${crop.y}%` }} />
      </div>
      {badge !== undefined && (
        <div style={{
          position: "absolute", right: -badgeSize * 0.3, top: -badgeSize * 0.3, width: badgeSize, height: badgeSize,
          borderRadius: "50%", background: C.orange, border: `3px solid ${C.white}`, boxSizing: "border-box",
          display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: FONT, fontWeight: 900, fontSize: badgeSize * 0.42, color: C.white,
          boxShadow: "0 6px 16px rgba(0,0,0,0.35)", letterSpacing: -1,
        }}>#{badge}</div>
      )}
    </div>
  );
};
