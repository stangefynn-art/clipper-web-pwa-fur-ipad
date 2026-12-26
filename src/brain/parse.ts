import type { Candidate } from '../core/types';
import { SCORE_KEYS } from '../core/types';
import { parseTime, clamp } from '../core/time';
import { totalScore } from '../core/select';
import { uid } from '../core/defaults';

export class AnswerError extends Error {}

/** Findet und repariert den JSON-Teil einer Antwort (Code-Zäune, Text drumherum, Kommas, abgeschnittenes Ende). */
export function extractJson(raw: string): any {
  let t = raw.replace(/^\uFEFF/, '').replace(/<think>[\s\S]*?<\/think>/g, '').trim();
  if (!t) throw new AnswerError('Die Zwischenablage ist leer. Bitte in Claude die Antwort kopieren.');
  const fence = [...t.matchAll(/```(?:json)?\s*\n?([\s\S]*?)```/gi)].map(m => m[1]!).filter(x => /[\[{]/.test(x)).sort((a, b) => b.length - a.length)[0];
  if (fence) t = fence;
  const i = t.search(/[\[{]/);
  if (i < 0) throw new AnswerError('In der Antwort ist kein JSON. Bitte Claude bitten: „Antworte nur mit gültigem JSON.“');
  t = t.slice(i);
  const end = balancedEnd(t);
  if (end > 0) t = t.slice(0, end);
  const fixed = fixJson(t);
  for (const s of [t, fixed, closeTruncated(fixed)]) { try { return JSON.parse(s); } catch { /* nächster Versuch */ } }
  throw new AnswerError('Die Antwort ist kein gültiges JSON. Bitte Claude bitten: „Bitte nur gültiges JSON, ohne weiteren Text.“');
}

/** Besucht alle Zeichen außerhalb von Zeichenketten. */
function scan(t: string, cb: (c: string, i: number) => boolean | void): void {
  let q = false;
  for (let i = 0; i < t.length; i++) {
    const c = t[i]!;
    if (q) { if (c === '\\') i++; else if (c === '"') q = false; }
    else if (c === '"') q = true;
    else if (cb(c, i)) return;
  }
}
function balancedEnd(t: string): number {
  let d = 0, e = -1;
  scan(t, (c, i) => {
    if (c === '{' || c === '[') d++;
    else if (c === '}' || c === ']') { d--; if (d === 0) { e = i + 1; return true; } }
  });
  return e;
}
function fixJson(t: string): string {
  let s = t;
  // Typografische Anführungszeichen nur ersetzen, wenn sie als JSON-Begrenzer dienen
  if (!/"\s*:/.test(s)) s = s.replace(/[“”„]/g, '"');
  s = s.replace(/([{,]\s*)[“”„](\w+)[“”]\s*:/g, '$1"$2":');
  let out = '', q = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i]!;
    if (q && c === '\\') { out += c + (s[++i] ?? ''); continue; }
    if (c === '"') q = !q;
    if (q && c === '\n') out += '\\n';
    else if (q && c === '\t') out += ' ';
    else if (q && c === '\r') continue;
    else if (!q && c === ',' && /^\s*[}\]]/.test(s.slice(i + 1, i + 60))) continue; // Komma vor Klammer
    else if (!q && c === '/' && s[i + 1] === '/') { while (i < s.length && s[i] !== '\n') i++; } // Kommentar
    else out += c;
  }
  return out.replace(/:\s*None\b/g, ': null').replace(/:\s*True\b/g, ': true').replace(/:\s*False\b/g, ': false');
}
/** Abgeschnittene Liste: letzten unvollständigen Eintrag weglassen, Klammern schließen. */
function closeTruncated(t: string): string {
  const st: string[] = []; let good = -1, goodSt: string[] = [];
  scan(t, (c, i) => {
    if (c === '{' || c === '[') st.push(c === '{' ? '}' : ']');
    else if (c === '}' || c === ']') { st.pop(); if (c === '}') { good = i + 1; goodSt = [...st]; } }
  });
  return good < 0 ? t : t.slice(0, good) + goodSt.reverse().join('');
}

const str = (v: any, max = 400) => (v == null ? '' : Array.isArray(v) ? v.join(', ') : String(v)).replace(/\s+/g, ' ').trim().slice(0, max);
const list = (v: any, n: number): string[] => (Array.isArray(v) ? v : typeof v === 'string' ? v.split(/[,;\n]|\s(?=#)/) : []).map(x => str(x, 200)).filter(Boolean).slice(0, n);
const bool = (v: any): boolean => v === true || (typeof v === 'string' && /^(ja|yes|true|wahr)/i.test(v.trim()));

export interface ParseResult { candidates: Candidate[]; problems: string[] }
/** Strenge Prüfung: Pflichtfelder, Zeiten innerhalb des Blocks, sinnvolle Länge. */
export function parseCandidates(raw: string, range: { start: number; end: number }, len: { min: number; max: number }): ParseResult {
  const o = extractJson(raw);
  const arr = Array.isArray(o) ? o : o.candidates ?? o.kandidaten ?? o.clips ?? (o.start != null ? [o] : null);
  if (!Array.isArray(arr)) throw new AnswerError('Die Antwort enthält keine Liste „candidates“. Wurde vielleicht die falsche Nachricht kopiert?');
  const candidates: Candidate[] = [], problems: string[] = [];
  arr.forEach((c: any, i: number) => {
    const bad = (t: string) => { problems.push(`Eintrag ${i + 1}: ${t}`); };
    if (!c || typeof c !== 'object') return bad('kein Objekt');
    const start = parseTime(c.start ?? ''), end = parseTime(c.end ?? '');
    if (start == null || end == null || end <= start) return bad('Start oder Ende fehlt');
    if (start < range.start - 3 || end > range.end + 15) return bad(`Zeit ${Math.round(start)}–${Math.round(end)} liegt nicht in diesem Block`);
    if (end - start < len.min * 0.4 || end - start > len.max * 1.8) return bad(`${Math.round(end - start)} Sek. ist keine brauchbare Länge`);
    const scores = {} as Candidate['scores']; let missing = 0;
    for (const k of SCORE_KEYS) { const v = c.scores?.[k] == null ? NaN : Number(c.scores[k]); if (!isFinite(v)) missing++; scores[k] = clamp(isFinite(v) ? v : 5, 1, 10); }
    if (missing > 2) return bad('Noten fehlen');
    if (c.standalone == null) return bad('Angabe zur Verständlichkeit fehlt');
    const hook = str(c.hook), titles = list(c.titles, 3).map(t => [...t].slice(0, 100).join(''));
    if (!hook && !titles.length) return bad('Hook und Titel fehlen');
    const pt = parseTime(c.punchline_t ?? c.punchline_time ?? '');
    const model = Number(c.score);
    candidates.push({
      id: uid('c'), start, end, category: str(c.category, 40) || 'Sonstiges', hook, punchline: str(c.punchline),
      punchline_t: pt != null && pt >= start && pt <= end ? pt : start + (end - start) * 0.75,
      standalone: bool(c.standalone), standalone_reason: str(c.standalone_reason), scores,
      score: totalScore(scores, c.score != null && isFinite(model) ? clamp(model, 1, 10) : undefined),
      reason: str(c.reason), titles: titles.length ? titles : [hook.slice(0, 100)],
      hashtags: list(c.hashtags, 8).map(h => '#' + h.replace(/[^\p{L}\p{N}_]/gu, '')).filter(h => h.length > 1),
      risks: list(c.risks, 6), ...(c.meme_texts ? { meme_texts: list(c.meme_texts, 3) } : {}),
    });
  });
  return { candidates, problems };
}

export interface FinalPick { id: string; score: number; keep: boolean; reason: string }
export function parseFinal(raw: string, ids: string[]): FinalPick[] {
  const o = extractJson(raw), arr = Array.isArray(o) ? o : o.ranking ?? o.finalists ?? o.auswahl ?? o.clips;
  if (!Array.isArray(arr)) throw new AnswerError('Die Antwort enthält keine Liste „ranking“.');
  const seen = new Set<string>(), out: FinalPick[] = [];
  for (const r of arr) {
    const id = str(r?.id, 40); if (!ids.includes(id) || seen.has(id)) continue; seen.add(id);
    const s = Number(r.score);
    out.push({ id, score: clamp(isFinite(s) ? s : 5, 1, 10), keep: r.keep == null ? true : bool(r.keep), reason: str(r.reason) });
  }
  if (!out.length) throw new AnswerError('Keine der Clip-Nummern aus der Antwort passt. Bitte die Anfrage noch einmal kopieren und in einen neuen Chat einfügen.');
  return out;
}
export function parseMemeTexts(raw: string): string[] {
  const o = extractJson(raw), l = list(Array.isArray(o) ? o : o.meme_texts, 3);
  if (!l.length) throw new AnswerError('In der Antwort stehen keine Textvorschläge.');
  return l;
}
