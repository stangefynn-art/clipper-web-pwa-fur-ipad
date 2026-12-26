import type { Part, Word } from './types';
import { round } from './time';
/** Schnittliste: welche Quell-Abschnitte in welcher Reihenfolge ins fertige Video kommen. */
export interface Edl { parts: Part[]; duration: number }
export const makeEdl = (parts: Part[]): Edl => { const p = parts.filter(x => x.e - x.s > 0.04).map(x => ({ s: x.s, e: x.e })); return { parts: p, duration: p.reduce((a, x) => a + x.e - x.s, 0) }; };
export function outToSrc(edl: Edl, t: number): number {
  for (const p of edl.parts) { const l = p.e - p.s; if (t < l) return p.s + t; t -= l; }
  return edl.parts.at(-1)?.e ?? 0;
}
export function srcToOut(edl: Edl, t: number, from = 0): number | null {
  let o = 0; for (let i = 0; i < edl.parts.length; i++) { const p = edl.parts[i]!; if (i >= from && t >= p.s - 1e-6 && t <= p.e + 1e-6) return o + t - p.s; o += p.e - p.s; }
  return null;
}
/** Wörter in Ausgabezeit; ein Wort im Teaser UND im Clip erscheint zweimal. */
export function mapWords(edl: Edl, words: Word[]): Word[] {
  const out: Word[] = []; let o = 0;
  for (const p of edl.parts) {
    for (const w of words) { const m = (w.s + w.e) / 2; if (m < p.s || m > p.e) continue; out.push({ w: w.w, s: round(o + Math.max(w.s, p.s) - p.s, 3), e: round(o + Math.min(w.e, p.e) - p.s, 3) }); }
    o += p.e - p.s;
  }
  return out;
}
/** Kürzt Sprechpausen auf `keep` Sekunden. */
export function trimPauses(parts: Part[], words: Word[], maxPause = 0.8, keep = 0.35): Part[] {
  const out: Part[] = [];
  for (const p of parts) {
    const ws = words.filter(w => w.e > p.s && w.s < p.e); let s = p.s;
    for (let i = 0; i + 1 < ws.length; i++) { const a = ws[i]!.e, b = ws[i + 1]!.s; if (b - a > maxPause) { out.push({ s, e: a + keep / 2 }); s = b - keep / 2; } }
    out.push({ s, e: p.e });
  }
  return out.map(p => ({ s: round(p.s, 3), e: round(p.e, 3) }));
}
export function clipParts(c: { start: number; end: number; parts: Part[] | null }): Part[] {
  if (!c.parts?.length) return [{ s: c.start, e: c.end }];
  const p = c.parts.map(x => ({ ...x })); p[0]!.s = c.start; p.at(-1)!.e = c.end; return p.filter(x => x.e > x.s);
}
