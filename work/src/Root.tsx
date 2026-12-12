import { Composition } from 'remotion';
import { Edit, TOTAL_FRAMES } from './Edit';
import { DURATION, FPS, HEIGHT, WIDTH } from './lib/timeline';

export const Root = () => (
  <Composition
    id="Edit"
    component={Edit}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={{}}
    calculateMetadata={() => ({ durationInFrames: DURATION, fps: FPS, width: WIDTH, height: HEIGHT })}
  />
);
