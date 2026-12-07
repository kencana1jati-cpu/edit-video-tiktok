import React from "react";
import { interpolate, Easing } from "remotion";

// Camera-style punch-in on the footage at given frames (no cutting, only scale).
export const punchScale = (frame: number, hits: number[]) => {
  // intro snap: start a bit zoomed and settle
  let s = interpolate(frame, [0, 12], [1.12, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  for (const h of hits) {
    if (frame >= h && frame < h + 40) {
      const up = interpolate(frame, [h, h + 4], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.quad) });
      const down = interpolate(frame, [h + 4, h + 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
      s *= 1 + 0.07 * up * (1 - down);
    }
  }
  return s;
};

export const Flash: React.FC<{ frame: number; hits: number[] }> = ({ frame, hits }) => {
  const h = hits.find((x) => frame >= x && frame < x + 5);
  if (h === undefined) return null;
  const o = interpolate(frame, [h, h + 5], [0.55, 0]);
  return <div style={{ position: "absolute", inset: 0, background: "white", opacity: o }} />;
};
