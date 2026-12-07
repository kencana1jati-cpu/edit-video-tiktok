import React from "react";
import { Composition } from "remotion";
import { CardTest } from "./CardTest";
import { Main } from "./Main";
import { BehindTest } from "./BehindTest";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Main" component={Main} durationInFrames={1368} fps={30} width={1080} height={1920} />
    <Composition id="CardTest" component={CardTest} durationInFrames={75} fps={30} width={1080} height={1920} />
    <Composition id="BehindTest" component={BehindTest} durationInFrames={1368} fps={30} width={1080} height={1920} defaultProps={{ variant: "A" as const }} />
  </>
);
