import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile } from "remotion";
import { Card } from "./Card";
import { buildCards } from "./layout";
import cues from "./cues.json";

const f = (s: number) => Math.round(s * 30);

const cards = buildCards();

export const Main: React.FC = () => (
  <AbsoluteFill style={{ background: "black" }}>
    <OffthreadVideo src={staticFile("footage.mp4")} />
    {cards.map((c, i) => <Card key={i} {...c} />)}
  </AbsoluteFill>
);
