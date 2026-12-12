/**
 * Edit blueprint — the single source of truth for the recreation.
 *
 * Reference: https://www.tiktok.com/@scarletevax/video/7660125785851759890
 * 31 s · 1080x1920 · 30 fps · 930 frames.
 *
 * Shot boundaries follow the reference's narrative beats (its six caption lines) because the
 * reference file itself could not be fetched from this sandbox (see README.md). Every number is
 * a working value that scripts/measure_ref.py is designed to overwrite once the reference exists.
 *
 * Dialogue map (scenepack transcript + episode transcripts):
 *   1 "Which authority will sit in judgment of my son's claim / on his own inheritance?"
 *     2 "That'll be mine."            -> S01E08 Small Council (Rhaenyra / Alicent)
 *   3 "You ruled this realm in all but name while my father lay ill."
 *     4 "How did you bear it?"       -> S03E03 (Alicent / Rhaenyra)
 *   5 "It's not the king who sits the Iron Throne these days, consister."
 *     6 "It's a queen."               -> S01E08 Small Council (Vaemond, to Rhaenys)
 */
import raw from './timeline.json';

export const FPS = raw.fps;
export const WIDTH = raw.width;
export const HEIGHT = raw.height;
export const DURATION = raw.duration;

export type Face = { x: number; y: number; h: number };

export type Shot = {
  slot: string;
  from: number;
  to: number;
  rate?: number;
  face: Face;
  push?: readonly (readonly [number, number])[];
  drift?: readonly (readonly [number, number])[];
};

export const SHOTS: readonly Shot[] = raw.shots as Shot[];

export type Caption = { from: number; to: number; lines: readonly string[]; punch?: boolean };
export const CAPTIONS: readonly Caption[] = raw.captions as Caption[];

export type Transition =
  | { kind: 'cut'; at: number }
  | { kind: 'blur'; at: number; frames: number; max: number }
  | { kind: 'whip'; at: number; frames: number; blur: number; slide: number };
export const CUTS: readonly Transition[] = raw.transitions as Transition[];

export type Flash = { at: number; frames: number; color: string; max: number };
export const FLASHES: readonly Flash[] = raw.flashes as Flash[];

export const GRADE = raw.grade;
