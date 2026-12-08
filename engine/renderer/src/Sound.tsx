import {Audio, Sequence, interpolate, staticFile, useVideoConfig} from 'remotion';
import type {Plan} from './types';

const db = (d: number) => Math.pow(10, d / 20);

// Music sits a set level under the voice and ducks further while someone is speaking; effects play at their cue.
export const Sound: React.FC<{p: Plan}> = ({p}) => {
  const {fps} = useVideoConfig();
  const m = p.layers?.music === false ? null : p.audio.music;
  const volume = (f: number) => {
    if (!m) return 0;
    const t = f / fps;
    const talking = p.audio.speech.some(([a, b]) => t >= a - 0.15 && t <= b + 0.25);
    const base = db(-m.db_under_voice);
    const fadeIn = interpolate(t, [0, 0.8], [0, 1], {extrapolateRight: 'clamp'});
    const out = p.ending === 'hard' ? 0.06 : Math.max(1.0, p.fade_out_s ?? 0);   // a hard cut stops the music with the picture
    const fadeOut = interpolate(t, [p.duration - out, p.duration], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return base * (talking ? db(-m.duck_db) : 1) * fadeIn * fadeOut;
  };
  return (
    <>
      {m && p.music_on && !m.plays ? <Audio src={staticFile(m.file.split('/').pop()!)} volume={volume} startFrom={Math.round((m.offset_s ?? 0) * fps)} /> : null}
      {m && p.music_on && m.plays ? m.plays.map((pl, i) => (
        // the music stops and restarts with the story (each play: where it starts, where it stops, where in the track)
        <Sequence key={`m${i}`} from={Math.round(pl.start * fps)} durationInFrames={Math.max(1, Math.round((pl.end - pl.start) * fps))}>
          <Audio src={staticFile(m.file.split('/').pop()!)} startFrom={Math.round(pl.offset * fps)}
            volume={(f: number) => volume(f + Math.round(pl.start * fps)) * Math.min(1, f / 3, (Math.round((pl.end - pl.start) * fps) - f) / 6)} />
        </Sequence>
      )) : null}
      {p.layers?.sfx === false ? null : p.audio.sfx.map((s, i) => (
        <Sequence key={i} from={Math.max(0, Math.round((s.start ?? s.at) * fps))} durationInFrames={Math.round(3.6 * fps)}>
          <Audio src={staticFile(s.file.split('/').pop()!)} volume={db(s.db)} />
        </Sequence>
      ))}
    </>
  );
};
