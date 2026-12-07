import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "./theme";

// Big beach name placed BEHIND the person (person-alpha layer is drawn on top of this).
export const BehindText: React.FC<{ lines: string[]; start: number; end: number; y: number; color?: string }> = ({ lines, start, end, y, color = C.white }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < start || frame >= end) return null;
  const inn = spring({ frame: frame - start, fps, durationInFrames: 12, config: { damping: 14, stiffness: 160 } });
  const out = interpolate(frame, [end - 8, end], [0, 1], { extrapolateLeft: "clamp" });
  const drift = (frame - start) * 0.25; // slow push
  const longest = Math.max(...lines.map((l) => l.length));
  const size = Math.min(260, 1000 / (longest * 0.72));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", flexDirection: "column", alignItems: "center",
      transform: `translateY(${(1 - inn) * 60 - drift}px) scale(${0.92 + 0.08 * inn})`, opacity: inn * (1 - out) }}>
      {lines.map((l, i) => (
        <div key={i} style={{ fontFamily: FONT, fontWeight: 900, fontSize: size, lineHeight: 0.92, color, letterSpacing: -2,
          textShadow: "0 6px 0 rgba(0,0,0,0.18), 0 14px 40px rgba(0,0,0,0.35)", whiteSpace: "nowrap" }}>{l}</div>
      ))}
    </div>
  );
};
