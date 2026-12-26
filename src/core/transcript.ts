import type { Segment, Transcript, Word } from './types';
import { round } from './time';

const SENT_END = /[.!?…]["'“”»)]*$/;
/** Baut aus Wörtern Sätze: Satzzeichen, lange Pausen oder zu große Länge trennen. */
export function wordsToSegments(words: Word[], firstId = 0, maxPause = 0.9, maxLen = 14): Segment[] {
  const out: Segment[] = []; let cur: Word[] = [];
  const flush = () => { if (cur.length) out.push({ id: firstId + out.length, start: cur[0]!.s, end: cur.at(-1)!.e, text: cur.map(w => w.w).join(' '), words: cur }); cur = []; };
  for (const w of words) {
    const prev = cur.at(-1);
    if (prev && (w.s - prev.e > maxPause || w.e - cur[0]!.s > maxLen)) flush();
    cur.push(w);
    if (SENT_END.test(w.w)) flush();
  }
  flush();
  return out;
}
const PHANTOM = [/untertitel(ung)?\s+(der|von|im auftrag)/i, /amara\.org/i, /^\W*(vielen dank|danke)\s+f(ü|ue)rs?\s+zuschauen\W*$/i, /^\W*thanks? (you )?for watching\W*$/i, /^\W*(copyright )?wdr \d{4}\W*$/i, /^\W*bis zum nächsten mal\W*$/i];
/** Entfernt typische Whisper-Erfindungen, Endlosschleifen und kaputte Zeiten. */
export function cleanWords(words: Word[], from: number, to: number): Word[] {
  let ws = words.filter(w => w.w.trim() && isFinite(w.s)).map(w => ({ w: w.w.trim(), s: w.s, e: isFinite(w.e) ? w.e : w.s + 0.2 }));
  if (PHANTOM.some(r => r.test(ws.map(w => w.w).join(' ')))) return [];
  // Schleifen: gleiche Wortfolge (1–6 Wörter) mehr als 4-mal hintereinander → nur einmal behalten
  for (let n = 1; n <= 6; n++) for (let i = 0; i + n * 5 <= ws.length; i++) {
    const key = (k: number) => ws.slice(k, k + n).map(w => w.w.toLowerCase()).join(' ');
    let r = 1; while (i + n * (r + 1) <= ws.length && key(i + n * r) === key(i)) r++;
    if (r > 4) ws.splice(i + n, n * (r - 1));
  }
  let last = from;
  const out: Word[] = [];
  for (const w of ws) {
    let s = Math.max(w.s, last), e = Math.max(w.e, s + 0.04);
    if (s >= to + 0.5) break;
    e = Math.min(e, s + 2.5); s = round(s, 3); e = round(e, 3);
    out.push({ w: w.w, s, e }); last = s;
  }
  for (let i = 0; i + 1 < out.length; i++) if (out[i]!.e > out[i + 1]!.s) out[i]!.e = Math.max(out[i]!.s + 0.02, out[i + 1]!.s);
  return out;
}
export const allWords = (t: Transcript | null | undefined): Word[] => t ? t.segments.flatMap(s => s.words) : [];
export const wordsIn = (words: Word[], s: number, e: number) => words.filter(w => (w.s + w.e) / 2 >= s && (w.s + w.e) / 2 <= e);
export const textIn = (t: Transcript, s: number, e: number) => wordsIn(allWords(t), s, e).map(w => w.w).join(' ');
/** Sätze: wie Segmente, aber über Segmentgrenzen hinweg, wenn kein Satzzeichen da war. */
export function sentences(t: Transcript): { start: number; end: number; text: string }[] {
  const out: { start: number; end: number; text: string }[] = [];
  for (const s of t.segments) {
    const p = out.at(-1);
    if (p && !SENT_END.test(p.text) && s.start - p.end < 0.7 && s.end - p.start < 25) { p.end = s.end; p.text += ' ' + s.text; }
    else out.push({ start: s.start, end: s.end, text: s.text });
  }
  return out;
}
export function validateTranscript(o: any): Transcript {
  if (!o || !Array.isArray(o.segments)) throw new Error('Das ist keine gültige transcript.json (Liste „segments“ fehlt).');
  const segments: Segment[] = [];
  for (const s of o.segments) {
    const start = Number(s.start), end = Number(s.end);
    if (!isFinite(start) || !isFinite(end) || end < start) continue;
    const words: Word[] = (Array.isArray(s.words) ? s.words : []).map((w: any) => ({ w: String(w.w ?? w.word ?? w.text ?? '').trim(), s: Number(w.s ?? w.start), e: Number(w.e ?? w.end) })).filter((w: Word) => w.w && isFinite(w.s) && isFinite(w.e));
    segments.push({ id: segments.length, start, end, text: String(s.text ?? words.map(w => w.w).join(' ')).trim(), words });
  }
  return { version: 1, language: String(o.language ?? ''), duration: Number(o.duration) || segments.at(-1)?.end || 0, model: String(o.model ?? 'import'), source: String(o.source ?? ''), segments };
}
/** Sprachbereiche, zu denen Whisper keinen (oder kaum) Text geliefert hat. */
export function missedRegions(words: Word[], regions: { s: number; e: number }[], minLen = 1.2): { s: number; e: number }[] {
  return regions.filter(r => r.e - r.s >= minLen && words.reduce((a, w) => a + Math.max(0, Math.min(w.e, r.e) - Math.max(w.s, r.s)), 0) < (r.e - r.s) * 0.3);
}
/** Setzt nachträglich erkannte Wörter an der richtigen Stelle ein. */
export function fillWords(words: Word[], extra: Word[]): Word[] {
  if (!extra.length) return words; const a = extra[0]!.s, b = extra.at(-1)!.e; return [...words.filter(w => w.s < a - 0.01 && (w.s + w.e) / 2 < a), ...extra, ...words.filter(w => (w.s + w.e) / 2 > b)].map((w, i, l) => i + 1 < l.length && w.e > l[i + 1]!.s ? { ...w, e: Math.max(w.s + 0.02, l[i + 1]!.s) } : w);
}
