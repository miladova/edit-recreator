import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from 'remotion';
import { CAPTIONS, CUTS, DURATION, FLASHES, SHOTS } from './lib/timeline';
import { Slot } from './lib/slot';
import { Caption } from './lib/caption';
import { Grade } from './lib/grade';
import { Flash, Fade, defocus } from './lib/fx';
import { clamp } from './lib/clamp';
import { Fonts } from './lib/fonts';

type InTx = { kind: 'blur'; frames: number; max: number } | { kind: 'whip'; frames: number; blur: number; slide: number } | { kind: 'cut' };

/** One shot, dressed with the half of the transition it participates in. */
const ShotLayer: React.FC<{ shot: (typeof SHOTS)[number]; prev: InTx | null; next: InTx | null }> = ({ shot, prev, next }) => {
  const g = useCurrentFrame();
  const dur = shot.to - shot.from;
  const local = g - shot.from;

  const outBlur = next?.kind === 'blur' ? defocus(local, dur - next.frames, dur, next.max) : 0;
  const outBlurW = next?.kind === 'whip' ? defocus(local, dur - next.frames, dur, next.blur) : 0;
  const outSlide = next?.kind === 'whip' ? interpolate(local, [dur - next.frames, dur], [0, -next.slide], { ...clamp }) : 0;
  const outOpacity = next?.kind === 'blur' ? interpolate(local, [dur - next.frames, dur], [1, 0], { ...clamp }) : 1;

  const inBlur = prev?.kind === 'blur' ? defocus(local, 0, prev.frames, prev.max) : 0;
  const inBlurW = prev?.kind === 'whip' ? defocus(local, 0, prev.frames, prev.blur) : 0;
  const inSlide = prev?.kind === 'whip' ? interpolate(local, [0, prev.frames], [prev.slide, 0], { ...clamp }) : 0;
  const inOpacity = prev?.kind === 'blur' ? interpolate(local, [0, prev.frames], [0, 1], { ...clamp }) : 1;

  const blur = Math.max(outBlur, inBlur, outBlurW, inBlurW);
  const slide = inSlide + outSlide;
  const opacity = Math.min(outOpacity, inOpacity);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        opacity,
        transform: `translate3d(${slide.toFixed(1)}px,0,0) scale(${1 + blur * 0.012})`,
        filter: blur > 0.2 ? `blur(${blur.toFixed(1)}px)` : undefined,
      }}
    >
      <Slot slot={shot.slot} from={shot.from} face={shot.face} zoom={shot.push} drift={shot.drift} rate={shot.rate ?? 1} />
    </div>
  );
};

export const Edit: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: '#05070a' }}>
      <Fonts />
      {SHOTS.map((shot, i) => (
        <Sequence key={shot.slot} from={shot.from} durationInFrames={shot.to - shot.from} name={shot.slot}>
          <ShotLayer shot={shot} prev={i > 0 ? (CUTS[i - 1] as InTx) : null} next={CUTS[i] as InTx} />
        </Sequence>
      ))}

      {CAPTIONS.map((c, i) => (
        <Sequence key={`cap-${i}`} from={c.from} durationInFrames={c.to - c.from} name={`caption-${i}`}>
          <Caption lines={c.lines} punch={c.punch} />
        </Sequence>
      ))}

      {FLASHES.map((f, i) => (
        <Flash key={`flash-${i}`} at={f.at} frames={f.frames} color={f.color} max={f.max} />
      ))}

      <Grade />

      <Fade to={900} outFrames={30} />
    </AbsoluteFill>
  );
};

export const TOTAL_FRAMES = DURATION;
