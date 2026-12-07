import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import face from "./face.json";
import { C } from "./theme";

// Hand-drawn-looking loop (~1.08 turns) around the head, drawn in 0.3 s, gone at scene end.
const TURNS = 1.08;
const N = 90;
const loopPath = (cx: number, cy: number, rx: number, ry: number, tilt: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= N; i++) {
    const a = -Math.PI * 0.62 + (i / N) * TURNS * Math.PI * 2;
    const wob = 1 + 0.035 * Math.sin(i / N * Math.PI * 2) + (i / N) * 0.05; // spiral slightly outwards
    const x = Math.cos(a) * rx * wob, y = Math.sin(a) * ry * wob;
    const xr = x * Math.cos(tilt) - y * Math.sin(tilt), yr = x * Math.sin(tilt) + y * Math.cos(tilt);
    pts.push(`${i ? "L" : "M"}${(cx + xr).toFixed(1)},${(cy + yr).toFixed(1)}`);
  }
  return pts.join(" ");
};

export const Ring: React.FC<{ start: number; end: number }> = ({ start, end }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < start || frame >= end) return null;
  const [x, y, w, h] = (face as number[][])[Math.min(frame, face.length - 1)];
  // head = face box + hair: centre slightly above face centre
  const cx = x + w / 2, cy = y + h * 0.4, rx = w * 0.66, ry = h * 0.8;
  const draw = interpolate(frame - start, [0, 0.3 * fps], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const fade = interpolate(frame, [end - 6, end], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: fade,
      filter: `drop-shadow(0 0 10px ${C.pink}) drop-shadow(0 0 22px ${C.pink}88)` }}>
      <path d={loopPath(cx, cy, rx, ry, -0.12)} fill="none" stroke={C.pink} strokeWidth={16} strokeLinecap="round"
        strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
    </svg>
  );
};
