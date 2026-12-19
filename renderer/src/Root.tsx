import {Composition, Still} from 'remotion';
import {WeeklyVideo} from './video/WeeklyVideo';
import {WeeklyPoster} from './WeeklyPoster';

export const RemotionRoot = () => (
  <>
    <Still id="WeeklyPoster" component={WeeklyPoster} width={1080} height={2320} />
    <Composition id="WeeklyVideo" component={WeeklyVideo} durationInFrames={1500}
      fps={30} width={1080} height={2320} />
  </>
);
