import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { clamp } from './clamp';

/**
 * Lower-third caption. Each line reveals on its own beat with a short rise, the way the
 * reference's burned-in captions are cut (line changes land on the dialogue, not on a timer).
 */
export type CaptionProps = {
  lines: readonly string[];
  punch?: boolean;
  size?: number;
  color?: string;
  /** frames after the caption starts before the whole block begins to leave */
  fadeOut?: number;
};

export const Caption: React.FC<CaptionProps> = ({ lines, punch = false, size, color, fadeOut = 12 }) => {
  const g = useCurrentFrame();
  const lineCount = lines.length;
  const stagger = punch ? 3 : 5;
  const rise = punch ? 18 : 16;

  // scrim: keeps the serif legible over bright throne-room stone
  const scrim = interpolate(g, [0, 14, Math.max(15, lineCount * stagger + 12), Math.max(16, lineCount * stagger + 12) + fadeOut], [0, 1, 1, 0], {
    ...clamp,
    easing: Easing.inOut(Easing.quad),
  });

  return (
    <AbsoluteFill pointerEvents="none">
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(6,12,18,0) 38%, rgba(6,12,18,0.34) 62%, rgba(6,12,18,0.62) 100%)',
          opacity: scrim,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: punch ? 1180 : 1210,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 6,
          padding: '0 72px',
          textAlign: 'center',
        }}
      >
        <div
          style={{
            height: 1,
            width: 34,
            marginBottom: 16,
            background: 'linear-gradient(90deg, rgba(226,190,138,0), rgba(226,190,138,0.85), rgba(226,190,138,0))',
            opacity: interpolate(g, [2, 16], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) }),
          }}
        />
        {lines.map((line, i) => {
          const start = i * stagger;
          const o = interpolate(g, [start, start + 12], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
          const y = interpolate(g, [start, start + 12], [rise, 0], { ...clamp, easing: Easing.out(Easing.quad) });
          return (
            <div
              key={line}
              style={{
                fontFamily: '"Cormorant Garamond", Georgia, serif',
                fontStyle: 'italic',
                fontWeight: punch ? 600 : 500,
                fontSize: size ?? (punch ? 66 : 46),
                lineHeight: 1.3,
                letterSpacing: '0.004em',
                color: color ?? (punch ? '#FFE4B8' : '#F7F0E4'),
                opacity: o,
                transform: `translateY(${y.toFixed(1)}px)`,
                textShadow:
                  punch
                    ? '0 2px 22px rgba(0,0,0,0.6), 0 0 60px rgba(255,206,150,0.35)'
                    : '0 3px 26px rgba(0,0,0,0.62), 0 0 46px rgba(255,206,150,0.16)',
              }}
            >
              {line}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
