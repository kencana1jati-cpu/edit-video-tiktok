import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { Card } from "./Card";
import { buildCards, HOLD } from "./layout";
import { BehindText } from "./BehindText";
import { Subtitles } from "./Subtitles";
import { punchScale, Flash } from "./Punch";
import cues from "./cues.json";
import { Sfx, buildSfx } from "./Sfx";
import { C } from "./theme";

const f = (s: number) => Math.round(s * 30);
const cards = buildCards();
export const MAP = { start: f(40.6), end: f(43.4) };

// Big names behind the head: after the cards leave until the scene ends; Kemasik: between "kelima" and the name.
const BEHIND: { lines: string[]; start: number; end: number }[] = [
  { lines: ["5 PANTAI", "TERENGGANU"], start: 0, end: f(cues.numbers[0].start) },
  ...cues.beaches.slice(0, 4).map((b) => ({
    lines: b.name.replace("Pantai ", "").toUpperCase().split(" ").length > 1 ? b.name.replace("Pantai ", "").toUpperCase().split(" ") : [b.name.replace("Pantai ", "").toUpperCase()],
    start: f(b.start + HOLD + 0.3), end: f(b.sceneEnd),
  })),
  { lines: ["KEMASIK"], start: f(cues.numbers[4].start), end: f(cues.beaches[4].start) },
];
const HITS = cues.numbers.map((n) => f(n.start));
const SFX = buildSfx(cards, BEHIND, HITS, MAP);

export const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const s = punchScale(frame, HITS);
  const cam: React.CSSProperties = { position: "absolute", inset: 0, transform: `scale(${s})`, transformOrigin: "50% 52%" };
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <div style={cam}><OffthreadVideo src={staticFile("footage.mp4")} /></div>
      {BEHIND.map((b, i) => <BehindText key={i} lines={b.lines} start={b.start} end={b.end} y={i === 0 ? 590 : 560} color={i === 0 ? C.blue : C.orange} />)}
      <div style={cam}><OffthreadVideo src={staticFile("person-alpha.webm")} transparent muted /></div>
      {cards.map((c, i) => <Card key={i} {...c} />)}
      <Subtitles hideFrom={MAP.start} hideTo={MAP.end} />
      <Flash frame={frame} hits={HITS} />
      <Sfx hits={SFX} />
    </AbsoluteFill>
  );
};
