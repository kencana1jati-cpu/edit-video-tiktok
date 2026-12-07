import cues from "./cues.json";
import { CardProps } from "./Card";
import { FPS } from "./theme";

type Crop = { zoom: number; x: number; y: number };
type Slot = { x: number; y: number; w: number; h: number };

// Face (from data/face.json): x ≈ 200–870, forehead ≈ 810, eyes ≈ 980+, chin ≈ 1330.
// Cards stay above y≈880 where they overlap the face column, so eyes & mouth stay clear.
const BIG_PORTRAIT: Slot = { x: 330, y: 470, w: 500, h: 600 };
const BIG_LANDSCAPE: Slot = { x: 360, y: 470, w: 620, h: 440 };
const SMALL_TOP: Slot = { x: 830, y: 330, w: 300, h: 340 };
const SMALL_SIDE: Slot = { x: 880, y: 760, w: 280, h: 220 };

const mirror = (s: Slot): Slot => ({ ...s, x: 1080 - s.x });

type BeachDef = { id: string; side: "L" | "R"; landscape: boolean; crops: [Crop, Crop, Crop] };
const DEFS: BeachDef[] = [
  { id: "keluang", side: "L", landscape: false, crops: [{ zoom: 1, x: 50, y: 50 }, { zoom: 1.7, x: 55, y: 30 }, { zoom: 2, x: 40, y: 85 }] },
  { id: "penarik", side: "R", landscape: false, crops: [{ zoom: 1, x: 50, y: 35 }, { zoom: 1.8, x: 90, y: 45 }, { zoom: 1.8, x: 80, y: 72 }] },
  { id: "tokjembal", side: "L", landscape: false, crops: [{ zoom: 1, x: 50, y: 50 }, { zoom: 2.2, x: 75, y: 62 }, { zoom: 1.5, x: 30, y: 45 }] },
  { id: "batuburok", side: "R", landscape: true, crops: [{ zoom: 1.12, x: 60, y: 40 }, { zoom: 1.7, x: 25, y: 40 }, { zoom: 1.8, x: 70, y: 50 }] },
  { id: "kemasik", side: "L", landscape: true, crops: [{ zoom: 1.12, x: 60, y: 40 }, { zoom: 2, x: 75, y: 70 }, { zoom: 1.5, x: 15, y: 20 }] },
];

export const HOLD = 3.0;     // s a card stays fully on screen (option B)
export const STAGGER = 0.12; // s between cards
const f = (s: number) => Math.round(s * FPS);

export const buildCards = (): CardProps[] =>
  cues.beaches.flatMap((b, bi) => {
    const d = DEFS[bi];
    const slots = [d.landscape ? BIG_LANDSCAPE : BIG_PORTRAIT, SMALL_TOP, SMALL_SIDE].map((s) => (d.side === "R" ? mirror(s) : s));
    const exit = Math.min(f(b.start + HOLD + 0.25), f(b.sceneEnd - 0.1));
    return slots.map((s, i) => ({
      ...s,
      src: `gambar/${d.id}-1.jpg`,
      crop: d.crops[i],
      badge: i === 0 ? b.n : undefined,
      enter: f(b.start + i * STAGGER),
      exit,
      seed: `${d.id}-${i}`,
      z: 3 - i,
    }));
  });
