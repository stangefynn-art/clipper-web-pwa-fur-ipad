import type { Transcript, Word, Signals } from './types';
import { allWords, sentences } from './transcript';
import { round, clamp } from './time';

export const LEAD = 0.3; // höchstens so viel vor dem Satzanfang
export interface SnapOpts { min: number; max: number; duration: number; signals?: Signals | null }
/** Rastet Start auf Satzanfang und Ende auf Satzende ein, lässt Platz für die Reaktion, hält Längen ein. */
export function snapRange(t: Transcript, start: number, end: number, o: SnapOpts): { start: number; end: number; moved: number } | null {
  const ss = sentences(t); if (!ss.length) return null;
  const near = (k: 'start' | 'end', v: number) => ss.reduce((a, b) => Math.abs(b[k] - v) < Math.abs(a[k] - v) ? b : a);
  // Start: Satz, in dem der Start liegt, sonst nächster Satzanfang
  let si = ss.findIndex(x => start >= x.start - 0.35 && start < x.end - 0.35);
  if (si < 0) si = ss.indexOf(near('start', start));
  let ei = ss.findIndex(x => end > x.start + 0.35 && end <= x.end + 0.35);
  if (ei < 0) ei = ss.indexOf(near('end', end));
  if (ei < si) ei = si;
  const len = () => ss[ei]!.end - ss[si]!.start;
  while (len() > o.max && ei > si) {
    // Der Satz am Rand, der weniger mit dem Wunschbereich zu tun hat, fällt weg.
    if (ss[ei]!.end - end > start - ss[si]!.start) ei--; else if (ss[si]!.start < start - 0.35) si++; else ei--;
  }
  while (len() < o.min) {
    const next = ss[ei + 1], prev = ss[si - 1];
    if (next && next.end - ss[si]!.start <= o.max && next.start - ss[ei]!.end < 6) ei++;
    else if (prev && ss[ei]!.end - prev.start <= o.max && ss[si]!.start - prev.end < 6) si--;
    else break;
  }
  const S = ss[si]!, E = ss[ei]!;
  const prevEnd = ss[si - 1]?.end ?? 0, nextStart = ss[ei + 1]?.start ?? o.duration;
  const s = Math.max(S.start - LEAD, Math.min(prevEnd + 0.02, S.start), 0);
  // Ende nach der Reaktion: bis zu 1,2 s Nachlauf, aber nie in den nächsten Satz
  let tail = 0.5;
  if (o.signals) { const sig = o.signals; const at = (x: number) => sig.laugh[Math.floor((x - sig.start) / sig.interval)] ?? 0; if (at(E.end + 0.6) > 0.4) tail = 1.2; }
  let e = Math.min(E.end + tail, Math.max(E.end, nextStart - 0.05), o.duration || Infinity);
  if (e - s > o.max) e = Math.max(E.end, s + o.max);
  return { start: round(s, 2), end: round(e, 2), moved: Math.abs(s - start) + Math.abs(e - end) };
}
/** Für das Ziehen mit dem Finger: nächste Wortgrenze innerhalb von `tol` Sekunden. */
export function snapToWord(words: Word[], t: number, side: 'start' | 'end', tol = 0.25): number {
  let best = t, d = tol;
  for (const w of words) { const v = side === 'start' ? w.s - 0.06 : w.e + 0.08; const x = Math.abs(v - t); if (x < d) { d = x; best = v; } }
  return round(Math.max(0, best), 2);
}
/** Leiseste Stelle nahe t (für saubere Schnitte). */
export function quietPoint(pcm: Float32Array, rate: number, t: number, radius = 0.08): number {
  const win = Math.round(rate * 0.01), c = Math.round(t * rate), r = Math.round(radius * rate);
  let best = c, min = Infinity;
  for (let i = clamp(c - r, 0, pcm.length - win); i <= Math.min(c + r, pcm.length - win); i += win >> 1) {
    let e = 0; for (let k = 0; k < win; k++) e += pcm[i + k]! ** 2;
    if (e < min) { min = e; best = i + (win >> 1); }
  }
  return best / rate;
}
export const iou = (a: { start: number; end: number }, b: { start: number; end: number }) => {
  const i = Math.max(0, Math.min(a.end, b.end) - Math.max(a.start, b.start));
  return i / (Math.max(a.end, b.end) - Math.min(a.start, b.start) || 1);
};
export { allWords };
