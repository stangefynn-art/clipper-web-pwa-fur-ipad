import type { Signals, Word } from './types';
import { FORMAT_VERSION } from './types';
import { db } from './dsp';
import { round } from './time';

export interface SecondFeatures { loudness_db: number[]; laugh: number[]; speech: number[] }
export interface Region { s: number; e: number }
const FRAME = 0.02;

/** Einfache Sprach-Erkennung nach Energie. Nur Rückfall, wenn das Silero-Modell nicht läuft. */
export function energyVad(pcm: Float32Array, rate: number): Region[] {
  const f = Math.round(rate * 0.03), n = Math.floor(pcm.length / f), e: number[] = [];
  for (let i = 0; i < n; i++) { let s = 0; for (let k = 0; k < f; k++) s += pcm[i * f + k]! ** 2; e.push(db(s / f)); }
  if (!n) return [];
  const sorted = [...e].sort((a, b) => a - b), floor = sorted[Math.floor(n * 0.1)]!, top = sorted[Math.floor(n * 0.95)]!;
  if (top < -55) return [];
  const th = Math.max(-55, Math.min(floor + 10, top - 12));
  return smoothRegions(e.map(x => x > th), 0.03);
}
/** Lücken schließen, Kurzes verwerfen, etwas Rand lassen. */
export function smoothRegions(on: boolean[], step: number, gap = 0.45, minLen = 0.2, pad = 0.15): Region[] {
  const r: Region[] = []; const end = on.length * step;
  for (let i = 0; i < on.length; i++) if (on[i]) { const s = i * step; while (i < on.length && on[i]) i++; r.push({ s, e: i * step }); }
  const m: Region[] = [];
  for (const x of r) { const p = m.at(-1); if (p && x.s - p.e < gap) p.e = x.e; else m.push({ ...x }); }
  const out: Region[] = [];
  for (const x of m) if (x.e - x.s >= minLen) { const y = { s: Math.max(0, x.s - pad), e: Math.min(end, x.e + pad) }; const p = out.at(-1); if (p && y.s <= p.e) p.e = y.e; else out.push(y); }
  return out;
}
/** Fasst Sprachbereiche zu Stücken bis `max` Sekunden zusammen (Whisper kann höchstens 30). */
export function packRegions(regions: Region[], max = 28, joinGap = 2): Region[] {
  const parts: Region[] = [];
  for (const r of regions) for (let s = r.s; s < r.e - 0.05; s += max) parts.push({ s, e: Math.min(r.e, s + max) });
  const out: Region[] = [];
  for (const p of parts) { const l = out.at(-1); if (l && p.e - l.s <= max && p.s - l.e <= joinGap) l.e = p.e; else out.push({ ...p }); }
  return out;
}
/** Lautstärke, Sprachanteil und grobe Lacher-Erkennung je Sekunde. */
export function secondFeatures(pcm: Float32Array, rate: number, speech: Region[]): SecondFeatures {
  const secs = Math.ceil(pcm.length / rate - 0.01), F = Math.round(FRAME * rate), nf = Math.floor(pcm.length / F), env = new Float32Array(nf), zc = new Float32Array(nf);
  for (let i = 0; i < nf; i++) { let e = 0, z = 0; for (let k = 0; k < F; k++) { const v = pcm[i * F + k]!; e += v * v; if (k && (v >= 0) !== (pcm[i * F + k - 1]! >= 0)) z++; } env[i] = Math.sqrt(e / F); zc[i] = z / F; }
  const out: SecondFeatures = { loudness_db: [], laugh: [], speech: [] }, per = Math.round(1 / FRAME);
  for (let s = 0; s < secs; s++) {
    let e = 0, c = 0; for (let i = s * per; i < Math.min(nf, (s + 1) * per); i++) { e += env[i]! ** 2; c++; }
    out.loudness_db.push(round(Math.max(-90, db(c ? e / c : 0)), 1));
    out.speech.push(round(speech.reduce((a, r) => a + Math.max(0, Math.min(r.e, s + 1) - Math.max(r.s, s)), 0), 2));
    // Lachen: Lautstärke pulsiert 3–6-mal pro Sekunde und ist dabei hell (viele Nulldurchgänge)
    const a = Math.max(0, s * per - 12), b = Math.min(nf, (s + 1) * per + 12), w = env.subarray(a, b), m = w.reduce((x, y) => x + y, 0) / (w.length || 1);
    let v = 0; for (const x of w) v += (x - m) ** 2; let bestR = 0;
    if (v > 0) for (let l = 8; l <= 16; l++) { let q = 0; for (let i = l; i < w.length; i++) q += (w[i]! - m) * (w[i - l]! - m); bestR = Math.max(bestR, q / v * w.length / (w.length - l)); }
    const depth = Math.sqrt(v / (w.length || 1)) / (m || 1), bright = zc.subarray(a, b).reduce((x, y) => x + y, 0) / (w.length || 1);
    out.laugh.push(m < 0.004 ? 0 : round(Math.min(1, Math.max(0, (bestR - 0.35) * 2)) * Math.min(1, depth * 1.6) * Math.min(1, bright * 9), 2));
  }
  return out;
}
export const emptySignals = (start: number): Signals => ({ version: FORMAT_VERSION, interval: 1, start, loudness_db: [], jump_db: [], speech: [], words_per_sec: [], pause: [], laugh: [] });
/** Ergänzt abgeleitete Reihen: Sprünge, Tempo, Pausen. */
export function finishSignals(sig: Signals, words: Word[]): Signals {
  const n = sig.loudness_db.length, L = sig.loudness_db;
  sig.jump_db = L.map((v, i) => { const p = L.slice(Math.max(0, i - 10), i).sort((a, b) => a - b); return p.length < 3 ? 0 : round(Math.max(0, v - p[p.length >> 1]!), 1); });
  sig.words_per_sec = Array(n).fill(0); for (const w of words) { const i = Math.floor(w.s - sig.start); if (i >= 0 && i < n) sig.words_per_sec[i]!++; }
  let run = 0; sig.pause = sig.speech.map(v => { run = v < 0.15 ? run + 1 : 0; return run; });
  return sig;
}
export function validateSignals(o: any): Signals {
  if (!o || !Array.isArray(o.loudness_db)) throw new Error('Das ist keine gültige signals.json (Reihe „loudness_db“ fehlt).');
  const n = o.loudness_db.length, arr = (a: any) => { const r = Array.isArray(a) ? a.slice(0, n).map((v: any) => Number(v) || 0) : []; while (r.length < n) r.push(0); return r; };
  const s: Signals = { version: 1, interval: Number(o.interval) || 1, start: Number(o.start) || 0, loudness_db: arr(o.loudness_db), jump_db: arr(o.jump_db), speech: arr(o.speech), words_per_sec: arr(o.words_per_sec), pause: arr(o.pause), laugh: arr(o.laugh) };
  if (o.scene) s.scene = arr(o.scene); if (o.chat) s.chat = arr(o.chat); return s;
}
/** Kurze Hinweise für das Modell, z. B. "laut +12dB, Lachen?, Chat x4". */
export function hintsFor(sig: Signals | null, s: number, e: number): string {
  if (!sig) return '';
  const a = Math.max(0, Math.floor((s - sig.start) / sig.interval)), b = Math.max(a + 1, Math.ceil((e - sig.start) / sig.interval));
  const mx = (x?: number[]) => x ? Math.max(0, ...x.slice(a, b)) : 0, h: string[] = [];
  const j = mx(sig.jump_db); if (j >= 9) h.push(`laut +${Math.round(j)}dB`);
  if (mx(sig.laugh) >= 0.5) h.push('Lachen?');
  if (mx(sig.words_per_sec) >= 6) h.push('sehr schnell');
  if (sig.chat) { const med = [...sig.chat].sort((x, y) => x - y)[sig.chat.length >> 1]! || 1, c = mx(sig.chat); if (c >= 5 && c / med >= 3) h.push(`Chat x${Math.round(c / med)}`); }
  if (mx(sig.scene) >= 0.5) h.push('Bildwechsel');
  return h.join(', ');
}
