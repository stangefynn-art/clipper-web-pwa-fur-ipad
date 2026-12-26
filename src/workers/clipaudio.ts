import { detectBeats, duckCurve, fade, interpPoints, lin, normalize, pitchShift, toMono, type Stereo } from '../core/dsp';
import { quietPoint } from '../core/snap';
import type { Edl } from '../core/edl';
export interface ClipAudioArg {
  /** Ton je Spur für den Bereich [base, base+Länge) in Quellzeit, 48 kHz */
  tracks: { ch: Stereo; role: 'mix' | 'sprache' | 'spiel' }[]; base: number; edl: Edl; rate: number; target: number;
  speech: { s: number; e: number }[]; // Ausgabezeit
  duckGame: boolean; mute: { s: number; e: number }[]; // Ausgabezeit
  voice: { t: number; semitones: number }[] | null; // Quellzeit, relativ zu clipStart
  clipStart: number;
  music: { ch: Stereo; db: number } | null; sfx: { ch: Stereo; t: number }[]; // Ausgabezeit
}
/** Baut den fertigen Ton eines Clips: schneiden, Effekte, mischen, Lautheit. */
export function buildClipAudio(a: ClipAudioArg): { ch: Stereo; before: number; after: number; beats: number[] } {
  const { rate, edl, base } = a, n = Math.round(edl.duration * rate), st = (c: Stereo): Stereo => c.length > 1 ? [c[0]!, c[1]!] : [c[0]!, c[0]!], out: Stereo = [new Float32Array(n), new Float32Array(n)], xf = Math.round(rate * 0.012);
  for (const tr of a.tracks) {
    let src = st(tr.ch);
    if (a.voice?.length && tr.role !== 'spiel') { const same = src[0] === src[1], sh = pitchShift(same ? [src[0]!] : src, rate, t => interpPoints(a.voice!, t + base - a.clipStart)); src = st(sh); }
    const mono = toMono(src), cut: Stereo = [new Float32Array(n), new Float32Array(n)]; let o = 0;
    edl.parts.forEach((p, i) => {
      const len = Math.min(n - o, Math.round((p.e - p.s) * rate));
      // Schnitt auf die leiseste nahe Stelle legen (±40 ms, nur Ton) und weich überblenden
      const s = i ? Math.round(quietPoint(mono, rate, p.s - base, 0.04) * rate) : Math.round((p.s - base) * rate);
      for (let c = 0; c < 2; c++) for (let k = 0; k < len; k++) { let g = 1; if (i && k < xf) g = k / xf; if (i < edl.parts.length - 1 && len - k < xf) g = Math.min(g, (len - k) / xf); cut[c]![o + k] = (src[c]![s + k] ?? 0) * g; }
      o += len;
    });
    const g = tr.role === 'spiel' && a.duckGame ? duckCurve(n, rate, a.speech, lin(-9)) : null;
    for (let c = 0; c < 2; c++) for (let k = 0; k < n; k++) out[c]![k]! += cut[c]![k]! * (g ? g[k]! : 1);
  }
  if (a.mute.length) { const g = duckCurve(n, rate, a.mute, 0, 0.01); for (const c of out) for (let k = 0; k < n; k++) c[k]! *= g[k]!; }
  for (const f of a.sfx) { const s = st(f.ch), at = Math.round(f.t * rate); for (let c = 0; c < 2; c++) for (let k = Math.max(0, -at); k < s[c]!.length && at + k < n; k++) out[c]![at + k]! += s[c]![k]! * 0.7; }
  let { before, after } = normalize(out, rate, a.target); let beats: number[] = [];
  if (a.music) { // Musik nach der Sprach-Lautheit mischen, damit das Verhältnis stimmt
    const m = st(a.music.ch), L = m[0]!.length, g = duckCurve(n, rate, a.speech, lin(-7), 0.3), ref = [m[0]!.slice(0, Math.min(L, rate * 30)), m[1]!.slice(0, Math.min(L, rate * 30))]; const ml = normalize(ref, rate, -14), k0 = lin((isFinite(ml.before) ? -14 - ml.before : 0) + a.music.db + 6);
    if (L) { for (let c = 0; c < 2; c++) for (let k = 0; k < n; k++) out[c]![k]! += m[c]![k % L]! * k0 * g[k]!; beats = detectBeats(toMono(m).subarray(0, Math.min(L, n)), rate).beats; }
    const r = normalize(out, rate, a.target); after = r.after; if (!isFinite(before)) before = r.before;
  }
  fade(out, rate, 0.04, 0.25); return { ch: out, before, after, beats };
}
