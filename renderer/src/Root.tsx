import {Composition, Still} from 'remotion';
import {WeeklyVideo} from './video/WeeklyVideo';
import {WeeklyPoster} from './WeeklyPoster';
import {WeeklyCover} from './WeeklyCover';

export const RemotionRoot = () => (
  <>
    <Still id="WeeklyPoster" component={WeeklyPoster} width={1080} height={2320} />
    <Still id="WeeklyCover" component={WeeklyCover} width={1440} height={1080}
      defaultProps={{aspect: '4x3'}} />
    <Still id="WeeklyCoverWide" component={WeeklyCover} width={1920} height={1080}
      defaultProps={{aspect: '16x9'}} />
    <Composition id="WeeklyVideo" component={WeeklyVideo} durationInFrames={1500}
      fps={30} width={1080} height={2320} />
  </>
);
