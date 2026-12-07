import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile } from "remotion";
import { BehindText } from "./BehindText";
import { Card } from "./Card";
import { buildCards } from "./layout";
import { C } from "./theme";

const cards = buildCards().filter((c) => c.src.includes("keluang"));
// variant A: text after cards leave (frame 290); variant B: with the cards (frame 200)
export const BehindTest: React.FC<{ variant: "A" | "B"; color?: string }> = ({ variant, color = C.white }) => (
  <AbsoluteFill>
    <OffthreadVideo src={staticFile("footage.mp4")} muted />
    {variant === "A"
      ? <BehindText lines={["BUKIT", "KELUANG"]} start={282} end={376} y={560} color={color} />
      : <BehindText lines={["BUKIT KELUANG"]} start={184} end={282} y={760} color={C.white} />}
    <OffthreadVideo src={staticFile("person-alpha.webm")} transparent muted />
    {cards.map((c, i) => <Card key={i} {...c} />)}
  </AbsoluteFill>
);
