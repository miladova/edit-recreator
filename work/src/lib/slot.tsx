import { Img, staticFile, useCurrentFrame } from 'remotion';
import { SLOT_ROOT, SLOTS, type SlotInfo } from '../slots.gen';
import { curve } from './curve';
import { GRADE, HEIGHT, WIDTH } from './timeline';

/** A single prepared slot, placed so its face lands on `face` and pushed in by `zoom`. */
export type SlotProps = {
  slot: string;
  /** global frame at which the slot's first source frame is shown */
  from: number;
  /** face box on screen (px) */
  face: { x: number; y: number; h: number };
  /** zoom multiplier over the shot, keyed on the shot's local frame */
  zoom?: readonly (readonly [number, number])[];
  /** extra x/y drift in output px, keyed on the shot's local frame */
  drift?: readonly (readonly [number, number])[];
  /** source frames per output frame (1 = real time) */
  rate?: number;
  opacity?: number;
  blur?: number;
  /** extra CSS filter on top of the blur */
  filter?: string;
  style?: React.CSSProperties;
};

export const Slot: React.FC<SlotProps> = ({
  slot,
  from,
  face,
  zoom,
  drift,
  rate = 1,
  opacity = 1,
  blur = 0,
  filter,
  style,
}) => {
  const g = useCurrentFrame();
  const info = SLOTS[slot] as SlotInfo;
  const local = Math.max(0, g - from);
  const pos = local * rate;
  const index = Math.max(0, Math.min(info.frames - 1, Math.floor(pos + 1e-6)));
  const z = zoom ? curve(local, zoom) : 1;
  const d = drift ? curve(local, drift) : 0;
  const src = staticFile(`${SLOT_ROOT}/${slot}/full/${String(index).padStart(4, '0')}.jpg`);

  // Face-sized placement, then grown just enough to cover the screen (no empty edges).
  const s = Math.max(face.h / info.face.h, WIDTH / info.width, HEIGHT / info.height) * z;
  const w = info.width * s;
  const h = info.height * s;
  const left = Math.min(WIDTH - w, Math.max(0, face.x + d - info.face.cx * w));
  const top = Math.min(HEIGHT - h, Math.max(0, face.y + d - info.face.cy * h));

  const gradeFilter = `brightness(${GRADE.brightness}) contrast(${GRADE.contrast}) saturate(${GRADE.saturate}) sepia(${GRADE.sepia}) hue-rotate(${GRADE.hue}deg)`;

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', opacity, filter: blur > 0.2 ? `blur(${blur.toFixed(1)}px)` : undefined, ...style }}>
      <Img
        src={src}
        style={{
          position: 'absolute',
          left: `${left}px`,
          top: `${top}px`,
          width: `${w}px`,
          height: `${h}px`,
          filter: filter ? `${filter} ${gradeFilter}` : gradeFilter,
        }}
      />
    </div>
  );
};
