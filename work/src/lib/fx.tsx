import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { clamp } from './clamp';

/** Full-frame colour flash, peaking at `at`. */
export const Flash: React.FC<{ at: number; frames?: number; color?: string; max?: number }> = ({
  at,
  frames = 6,
  color = '#ffffff',
  max = 1,
}) => {
  const g = useCurrentFrame();
  const o = interpolate(g, [at - 1, at, at + frames], [0, max, 0], {
    ...clamp,
    easing: Easing.out(Easing.quad),
  });
  return <AbsoluteFill style={{ background: color, opacity: o, pointerEvents: 'none' }} />;
};

/** Whole-frame fade to black (or from black). */
export const Fade: React.FC<{ from?: number; to?: number; inFrames?: number; outFrames?: number }> = ({
  from = 0,
  to = 0,
  inFrames = 0,
  outFrames = 30,
}) => {
  const g = useCurrentFrame();
  const o = inFrames > 0 ? interpolate(g, [from, from + inFrames], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) }) : 0;
  const o2 = to > 0 ? interpolate(g, [to, to + outFrames], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) }) : 0;
  return <AbsoluteFill style={{ background: '#000', opacity: Math.max(o, o2), pointerEvents: 'none' }} />;
};

/** Soft defocus ramp used inside a transition (0 → max). */
export const defocus = (g: number, a: number, b: number, max: number) =>
  interpolate(g, [a, b], [0, max], { ...clamp, easing: Easing.inOut(Easing.quad) });
