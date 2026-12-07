import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile } from "remotion";
import { Card } from "./Card";

// Demo of the card component only (positions are placeholders; real layout is step 4)
export const CardTest: React.FC = () => (
  <AbsoluteFill>
    <OffthreadVideo src={staticFile("footage.mp4")} muted startFrom={Math.round(6.14 * 30)} />
    <Card src="gambar/keluang-1.jpg" x={300} y={420} w={440} h={560} badge={1} enter={0} exit={75} seed="a" z={3} />
    <Card src="gambar/penarik-1.jpg" x={820} y={330} w={260} h={360} badge={2} enter={4} exit={75} seed="b" z={2} />
    <Card src="gambar/batuburok-1.jpg" x={800} y={700} w={300} h={210} badge={4} enter={8} exit={75} seed="c" z={1} />
  </AbsoluteFill>
);
