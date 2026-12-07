import React from "react";
import { Audio, Sequence, staticFile } from "remotion";
import cues from "./cues.json";
import subs from "./subs.json";
import { CardProps } from "./Card";

const f = (s: number) => Math.round(s * 30);
type Hit = { at: number; file: string; vol: number };

export const buildSfx = (cards: CardProps[], behind: { start: number }[], hits: number[], map: { start: number }): Hit[] => {
  const out: Hit[] = [
    { at: 0, file: "impact", vol: 0.24 },
    { at: 0, file: "whoosh_short", vol: 0.18 },
  ];
  hits.forEach((h) => {
    out.push({ at: Math.max(0, h - 8), file: "whoosh", vol: 0.2 });
    out.push({ at: h, file: "impact", vol: 0.22 });
  });
  cards.forEach((c, i) => out.push({ at: c.enter, file: `pop${(i % 3) + 1}`, vol: 0.2 }));
  behind.slice(1).forEach((b) => out.push({ at: b.start, file: "whoosh_short", vol: 0.15 }));
  subs.forEach((p) => {
    if (!p.big || p.bigAt === null) return;
    const at = f(p.bigAt);
    if (hits.some((h) => Math.abs(h - at) < 6) || at >= map.start - 30) return; // ordinal words already have an impact
    out.push({ at, file: "tick", vol: 0.12 });
  });
  out.push({ at: map.start - 24, file: "riser", vol: 0.18 });
  out.push({ at: map.start, file: "impact", vol: 0.24 });
  return out;
};

export const Sfx: React.FC<{ hits: Hit[] }> = ({ hits }) => (
  <>
    {hits.map((h, i) => (
      <Sequence key={i} from={h.at} durationInFrames={h.file === "impact" || h.file === "riser" ? 30 : 18} layout="none">
        <Audio src={staticFile(`sfx/${h.file}.wav`)} volume={h.vol} />
      </Sequence>
    ))}
  </>
);
