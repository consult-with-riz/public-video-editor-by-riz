import {Composition} from 'remotion';
import {Edit} from './Edit';
import type {Plan} from './types';

// The plan is passed in as input props; its format and length set the composition.
export const Root: React.FC = () => (
  <Composition
    id="Edit"
    component={Edit as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => {
      const p = props as unknown as Plan;
      return {
        width: p.format.width,
        height: p.format.height,
        fps: p.format.fps,
        durationInFrames: Math.round(p.duration * p.format.fps),
      };
    }}
  />
);
