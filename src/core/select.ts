import type { Candidate, Rejected, Transcript, Signals, ScoreKey } from './types';
import { SCORE_KEYS } from './types';
import { iou, snapRange } from './snap';
import { round } from './time';

export interface SelectOpts { min_score: number; per_hour: number; per_stream: number; hours: number; min_len: number; max_len: number }
/** Gesamtnote rechnet die App selbst: Hook und Pointe zählen doppelt; ein Ausreißer nach unten zieht runter. */
export function totalScore(s: Record<ScoreKey, number>, model?: number): number {
  const w: Record<ScoreKey, number> = { hook: 2, punchline: 2, clarity: 1.5, emotion: 1, shareability: 1.5 };
  const avg = SCORE_KEYS.reduce((a, k) => a + s[k] * w[k], 0) / 8, low = Math.min(...SCORE_KEYS.map(k => s[k]));
  const own = Math.min(avg, low + 3); return round(model != null && isFinite(model) ? Math.min(own + 0.5, (own + model) / 2) : own, 1);
}
/** Grenzen einrasten; wirft Kandidaten raus, die im Transkript nicht vorkommen. */
export function groundCandidates(cs: Candidate[], t: Transcript, sig: Signals | null, o: SelectOpts): { ok: Candidate[]; bad: Rejected[] } {
  const ok: Candidate[] = [], bad: Rejected[] = [], a = t.segments[0]?.start ?? 0, b = t.segments.at(-1)?.end ?? 0;
  for (const c of cs) {
    if (c.start < a - 5 || c.start > b + 1 || c.end > b + 10) { bad.push({ ...c, rejected_reason: 'Zeitangabe kommt im Video nicht vor' }); continue; }
    const s = snapRange(t, c.start, c.end, { min: o.min_len, max: o.max_len, duration: t.duration, signals: sig });
    if (!s) { bad.push({ ...c, rejected_reason: 'An dieser Stelle wird nicht gesprochen' }); continue; }
    if (s.end - s.start > o.max_len + 3) { bad.push({ ...c, start: s.start, end: s.end, rejected_reason: `Zu lang (${Math.round(s.end - s.start)} Sek.)` }); continue; }
    if (s.end - s.start < o.min_len * 0.6) { bad.push({ ...c, start: s.start, end: s.end, rejected_reason: `Zu kurz (${Math.round(s.end - s.start)} Sek.)` }); continue; }
    ok.push({ ...c, start: s.start, end: s.end, punchline_t: Math.min(s.end, Math.max(s.start, c.punchline_t)) });
  }
  return { ok, bad };
}
/** Überlappende Kandidaten: der bessere bleibt, der andere wird aussortiert. */
export function dedupe(cs: Candidate[], thr = 0.35): { ok: Candidate[]; bad: Rejected[] } {
  const ok: Candidate[] = [], bad: Rejected[] = [];
  for (const c of [...cs].sort((x, y) => y.score - x.score)) {
    const d = ok.find(o => iou(o, c) > thr || overlapShare(o, c) > 0.6); if (d) bad.push({ ...c, rejected_reason: `Gleicher Moment wie „${d.titles[0] ?? d.hook}“` }); else ok.push(c);
  }
  return { ok, bad };
}
const overlapShare = (a: Candidate, b: Candidate) => Math.max(0, Math.min(a.end, b.end) - Math.max(a.start, b.start)) / Math.min(a.end - a.start, b.end - b.start);
/** Endauswahl: Mindestnote, Verständlichkeit, Obergrenzen, Abwechslung. */
export function selectBest(cs: Candidate[], o: SelectOpts): { best: Candidate[]; rejected: Rejected[] } {
  const d = dedupe(cs), rejected = [...d.bad], pool: Candidate[] = [];
  for (const c of d.ok) {
    if (!c.standalone) rejected.push({ ...c, rejected_reason: 'Ohne Vorwissen nicht verständlich' + (c.standalone_reason ? `: ${c.standalone_reason}` : '') });
    else if (c.score < o.min_score) rejected.push({ ...c, rejected_reason: `Note ${String(c.score).replace('.', ',')} liegt unter ${o.min_score}` });
    else pool.push(c);
  }
  const max = Math.min(o.per_stream, Math.max(1, Math.round(o.per_hour * Math.max(o.hours, 1 / o.per_hour)))), best: Candidate[] = [], count = new Map<string, number>();
  while (pool.length && best.length < max) { // gleiche Kategorie wird mit jedem Mal unattraktiver
    const val = (c: Candidate) => c.score - 0.5 * (count.get(c.category.toLowerCase()) ?? 0); let i = 0; pool.forEach((c, k) => { if (val(c) > val(pool[i]!)) i = k; });
    const c = pool.splice(i, 1)[0]!; best.push(c); const k = c.category.toLowerCase(); count.set(k, (count.get(k) ?? 0) + 1);
  }
  for (const c of pool) rejected.push({ ...c, rejected_reason: `Gut, aber es gab bessere (Grenze: ${max} Clips)` });
  return { best, rejected };
}
/** Konsens für schwache Modelle: nur was in mindestens `need` Durchläufen ähnlich vorkommt, zählt voll. */
export function consensus(runs: Candidate[][], need = 2): Candidate[] {
  const groups: { items: Candidate[]; runs: Set<number> }[] = [];
  runs.forEach((r, ri) => r.forEach(c => { const g = groups.find(x => x.items.some(i => iou(i, c) > 0.4)); if (g) { g.items.push(c); g.runs.add(ri); } else groups.push({ items: [c], runs: new Set([ri]) }); }));
  const med = (a: number[]) => { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]!; };
  return groups.map(g => {
    const top = [...g.items].sort((a, b) => b.score - a.score)[0]!, scores = Object.fromEntries(SCORE_KEYS.map(k => [k, med(g.items.map(i => i.scores[k]))])) as Candidate['scores'], agree = g.runs.size >= need;
    return { ...top, start: med(g.items.map(i => i.start)), end: Math.max(med(g.items.map(i => i.end)), med(g.items.map(i => i.start)) + 1), scores, standalone: g.items.filter(i => i.standalone).length * 2 >= g.items.length, score: round(totalScore(scores) - (agree ? 0 : 1.5), 1) };
  });
}
