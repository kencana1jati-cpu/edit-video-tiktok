import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile } from "remotion";
import { Card } from "./Card";
import { buildCards } from "./layout";
import { Ring } from "./Ring";
import cues from "./cues.json";

const f = (s: number) => Math.round(s * 30);

const cards = buildCards();

export const Main: React.FC = () => (
  <AbsoluteFill style={{ background: "black" }}>
    <OffthreadVideo src={staticFile("footage.mp4")} />
    {/* emphasis rings on pertama..kelima, until the scene ends (behind the cards) */}
    {cues.numbers.map((n, i) => <Ring key={"r" + i} start={f(n.start)} end={f(cues.beaches[i].sceneEnd)} />)}
    {cards.map((c, i) => <Card key={i} {...c} />)}
  </AbsoluteFill>
);
