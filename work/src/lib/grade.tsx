import { AbsoluteFill } from 'remotion';
import { GRADE } from './timeline';
import { Grain } from './grain';

/**
 * The reference's colour treatment: warm highlights, cool shadows, a lifted black point and a
 * fine grain. Implemented as stacked blends so it survives any source grade.
 */
export const Grade: React.FC<{ grain?: boolean }> = ({ grain = true }) => (
  <AbsoluteFill pointerEvents="none">
    {/* warm highlight wash, top-left */}
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'radial-gradient(130% 90% at 18% -10%, rgba(255,198,150,0.55), rgba(255,150,95,0) 58%), radial-gradient(90% 70% at 95% 8%, rgba(255,170,120,0.28), rgba(255,150,95,0) 60%)',
        mixBlendMode: 'screen',
        opacity: GRADE.warm,
      }}
    />
    {/* cool shadow lift */}
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: 'linear-gradient(180deg, rgba(18,34,46,0.22), rgba(8,16,24,0.42))',
        mixBlendMode: 'multiply',
        opacity: GRADE.cool,
      }}
    />
    {/* gentle edge falloff keeps the vertical frame from feeling like a crop */}
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'radial-gradient(120% 95% at 50% 42%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.62) 100%)',
        opacity: GRADE.vignette,
      }}
    />
    {grain && <Grain opacity={GRADE.grain} />}
  </AbsoluteFill>
);
