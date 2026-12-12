import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';

/** Fine film grain: four pre-baked tiles cycled deterministically so frames never shimmer randomly. */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.11 }) => {
  const g = useCurrentFrame();
  const tile = Math.floor(g / 2) % 4;
  const x = (g * 37) % 256;
  const y = (g * 91) % 256;
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `url(${staticFile(`grain/g${tile}.png`)})`,
        backgroundRepeat: 'repeat',
        backgroundPosition: `${x}px ${y}px`,
        mixBlendMode: 'overlay',
        opacity,
        pointerEvents: 'none',
      }}
    />
  );
};
