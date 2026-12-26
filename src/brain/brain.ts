import { signal } from '@preact/signals';
import type { Candidate, Clip, Rejected, VideoRecord } from '../core/types';
import { clipFromCandidate } from '../core/defaults';
import { consensus, dedupe, groundCandidates, selectBest, type SelectOpts } from '../core/select';
import { all, del, get, kvGet, put, settings, table, type BrainJob } from '../data/db';
import { asset, llm } from '../media/remotes';
import { awake } from '../media/capabilities';
import { AnswerError, parseCandidates, parseFinal } from './parse';
import { finalPrompt, findPrompt, makeBlocks } from './prompts';

/** Gemeinsame Schnittstelle aller Gehirne, die selbst antworten können. Die Claude-Brücke läuft über die Zwischenablage. */
export interface Brain { name: string; passes: number; prepare?(on: (t: string, p: number) => void): Promise<void>; ask(prompt: string, o: { pass: number; signal: AbortSignal; on?: (t: string) => void }): Promise<string>; done?(): void }

export const LOCAL_MODELS = [
  { id: 'onnx-community/Qwen3-0.6B-ONNX', label: 'Sehr klein (Qwen3 0,6B)', mb: 570 },
  { id: 'onnx-community/Qwen2.5-1.5B-Instruct', label: 'Klein (Qwen2.5 1,5B)', mb: 1222 },
  { id: 'onnx-community/Qwen3-1.7B-ONNX', label: 'Größer (Qwen3 1,7B)', mb: 1426 },
];
export const API_MODELS = [
  { id: 'claude-opus-5-6', label: 'Claude Opus 5.6 (stark)', in: 4, out: 20 }, { id: 'claude-sonnet-5-6', label: 'Claude Sonnet 5.6 (günstiger)', in: 2, out: 10 }, { id: 'claude-haiku-5-5', label: 'Claude Haiku 5.5 (am günstigsten)', in: 0.1, out: 0.5 },
];
export function localBrain(): Brain {
  return { name: 'Lokales Modell', passes: 3,
    prepare: on => llm.call('load', { base: asset(''), model: settings.value.local_model }, { onProgress: p => on('Modell wird geladen', p.loaded / p.total) }),
    ask: (prompt, o) => llm.call('ask', { prompt, temperature: o.pass ? 0.6 : 0, maxTokens: 1800 }, { signal: o.signal, onProgress: p => o.on?.(`${p.tokens} Wörter geschrieben`) }), done: () => llm.stop() };
}
export function apiBrain(): Brain {
  return { name: 'Eigener Key', passes: 1, async ask(prompt, o) {
    const key = await kvGet<string>('api_key'); if (!key) throw new Error('Es ist kein API-Key eingetragen. Bitte unter „Mehr Optionen → Clip-Suche“ eintragen.');
    const { default: Anthropic } = await import('@anthropic-ai/sdk'), c = new Anthropic({ apiKey: key, dangerouslyAllowBrowser: true });
    try {
      const s = c.beta.messages.stream({ model: settings.value.api_model, max_tokens: 16000, output_config: { effort: 'medium' }, betas: ['server-side-fallback-2026-07-01'], fallbacks: settings.value.api_model.includes('haiku') ? undefined : 'default', messages: [{ role: 'user', content: prompt }] }, { signal: o.signal });
      s.on('text', () => o.on?.('Claude antwortet')); const m = await s.finalMessage(); if (m.stop_reason === 'refusal') throw new Error('Claude hat diesen Block abgelehnt. Er wird übersprungen, wenn du „Block überspringen“ tippst.');
      return m.content.map(b => b.type === 'text' ? b.text : '').join('');
    } catch (e: any) {
      if (e instanceof Anthropic.APIUserAbortError) throw new DOMException('Abgebrochen', 'AbortError'); if (e instanceof Anthropic.AuthenticationError) throw new Error('Der API-Key wird nicht angenommen. Bitte prüfen, ob er vollständig eingetragen ist.');
      if (e instanceof Anthropic.RateLimitError) throw new Error('Zu viele Anfragen oder dein Ausgabenlimit ist erreicht. Bitte später noch einmal versuchen.'); if (e instanceof Anthropic.APIConnectionError) throw new Error('Keine Verbindung zu Claude. Bitte die Internetverbindung prüfen.'); throw e;
    } } };
}
const len = () => ({ min: settings.value.min_len, max: settings.value.max_len });
const hash = (v: VideoRecord) => [v.range.join('-'), v.analyzed_to, settings.value.brain === 'lokal' ? 'l' : 's', settings.value.block_minutes].join('|');
export async function ensureJob(v: VideoRecord): Promise<BrainJob> {
  const j = await get('brain', v.id), h = hash(v); if (j && j.hash === h) return j; const t = await get('transcripts', v.id); if (!t) throw new Error('Zuerst muss das Video zu Text werden (Schritt 2).');
  const inRange = { ...t, segments: t.segments.filter(s => s.end > v.range[0] && s.start < v.range[1]) }, local = settings.value.brain === 'lokal', bl = makeBlocks(inRange, local ? 4 : settings.value.block_minutes, local ? 30 : settings.value.overlap_seconds); if (!bl.length) throw new Error('In diesem Abschnitt gibt es keinen Text.');
  const n: BrainJob = { id: v.id, blocks: bl.map(b => ({ ...b, answer: null, problems: [] })), found: [], stage: 'suche', hash: h }; await put('brain', n); return n;
}
const rulesFor = (v: VideoRecord) => { const c = table('campaigns').value.find(x => x.id === v.campaign_id); return c ? [...c.rules, c.min_length || c.max_length ? `Länge ${c.min_length ?? 0} bis ${c.max_length ?? '∞'} Sekunden` : ''].filter(Boolean).map(r => '- ' + r).join('\n') : ''; };
export async function blockPrompt(v: VideoRecord, j: BrainJob, i: number): Promise<string> { const t = (await get('transcripts', v.id))!, s = (await get('signals', v.id)) ?? null; return findPrompt(t, s, j.blocks[i]!, j.blocks.length, settings.value, await all('examples'), rulesFor(v)); }
/** Nimmt eine Antwort an, prüft sie und speichert den Fortschritt sofort. */
export async function submitBlock(j: BrainJob, i: number, raw: string): Promise<BrainJob> { const b = j.blocks[i]!, r = parseCandidates(raw, b, len()); if (!r.candidates.length && r.problems.length) throw new AnswerError(`Kein Eintrag ist brauchbar (${r.problems[0]}). Gehört die Antwort zu diesem Block?`); return storeBlock(j, i, r.candidates, r.problems); }
async function storeBlock(j: BrainJob, i: number, cs: Candidate[], problems: string[]): Promise<BrainJob> { const old = new Set(j.blocks[i]!.answer ?? []), n: BrainJob = { ...j, found: [...j.found.filter(c => !old.has(c.id)), ...cs], blocks: j.blocks.map((b, k) => k === i ? { ...b, answer: cs.map(c => c.id), problems } : b) }; if (n.blocks.every(b => b.answer)) n.stage = 'finale'; await put('brain', n); return n; }
export const skipBlock = (j: BrainJob, i: number) => storeBlock(j, i, [], ['übersprungen']);
export function selectOpts(v: VideoRecord): SelectOpts { const s = settings.value; return { min_score: s.min_score, per_hour: s.per_hour, per_stream: s.per_stream, hours: (v.range[1] - v.range[0]) / 3600, min_len: s.min_len, max_len: s.max_len }; }
export interface Finale { finalists: Candidate[]; out: Rejected[]; max: number }
export async function finale(v: VideoRecord, j: BrainJob): Promise<Finale> {
  const t = (await get('transcripts', v.id))!, s = (await get('signals', v.id)) ?? null, o = selectOpts(v), g = groundCandidates(j.found, t, s, o), d = dedupe(g.ok), max = Math.min(o.per_stream, Math.max(1, Math.round(o.per_hour * Math.max(o.hours, 1 / o.per_hour)))), good = d.ok.filter(c => c.score >= o.min_score - 1.5), fin = good.slice(0, Math.max(6, Math.min(24, max * 3)));
  return { finalists: fin, out: [...g.bad, ...d.bad, ...d.ok.filter(c => !fin.includes(c)).map(c => ({ ...c, rejected_reason: `Note ${String(c.score).replace('.', ',')} reicht nicht für die Endrunde` }))], max };
}
export async function finalePrompt(v: VideoRecord, f: Finale): Promise<string> { return finalPrompt(f.finalists, (await get('transcripts', v.id))!, f.max, settings.value, await all('examples')); }
/** Wendet die Endrunde an (raw = null: ohne zweite Runde) und legt die Clips an. Bereits geprüfte Clips bleiben erhalten. */
export async function applyFinale(v: VideoRecord, j: BrainJob, f: Finale, raw: string | null): Promise<{ best: number; rejected: number }> {
  let cs = f.finalists; const dropped: Rejected[] = [...f.out];
  if (raw != null && cs.length) { const picks = new Map(parseFinal(raw, cs.map(c => c.id)).map(p => [p.id, p])); cs = cs.flatMap(c => { const p = picks.get(c.id); if (!p) { return [c]; } const n = { ...c, score: p.score, reason: p.reason || c.reason }; if (!p.keep) { dropped.push({ ...n, rejected_reason: 'In der Endrunde aussortiert' + (p.reason ? `: ${p.reason}` : '') }); return []; } return [n]; }); }
  const r = selectBest(cs, selectOpts(v)), used = new Set([...table('renders').value.map(x => x.clip_id), ...table('queue').value.map(x => x.clip_id), ...table('posted').value.map(x => x.clip_id)]), old = table('clips').value.filter(c => c.video_id === v.id), keep = (c: Clip) => ['ja', 'nein', 'vielleicht'].includes(c.status) || used.has(c.id); await del('clips', ...old.filter(c => !keep(c)).map(c => c.id)); const kept = old.filter(keep), fresh = r.best.filter(c => !kept.some(k => Math.abs(k.start - c.start) < 8 && Math.abs(k.end - c.end) < 15));
  await put('clips', ...fresh.map(c => clipFromCandidate(c, v.id, { campaign_id: v.campaign_id })), ...[...r.rejected, ...dropped].filter(c => !kept.some(k => k.id === c.id)).map(c => clipFromCandidate(c, v.id, { status: 'aussortiert', rejected_reason: c.rejected_reason, campaign_id: v.campaign_id }))); await put('brain', { ...j, stage: 'fertig' }); return { best: r.best.length, rejected: r.rejected.length + dropped.length };
}
export interface AutoState { video: string; text: string; p: number }
export const autoState = signal<AutoState | null>(null);
let ac: AbortController | null = null; export const cancelAuto = () => ac?.abort();
/** Automatischer Ablauf für lokales Modell und eigenen Key. */
export async function runAuto(v: VideoRecord): Promise<{ best: number; rejected: number }> {
  if (ac) throw new Error('Die Suche läuft schon.'); ac = new AbortController(); const sg = ac.signal, b = settings.value.brain === 'lokal' ? localBrain() : apiBrain(), set = (text: string, p: number) => { autoState.value = { video: v.id, text, p }; };
  try { return await awake(async () => {
    set('Wird vorbereitet', 0); await b.prepare?.(set); let j = await ensureJob(v);
    for (let i = 0; i < j.blocks.length; i++) { if (j.blocks[i]!.answer) continue; const pr = await blockPrompt(v, j, i), runs: Candidate[][] = [], probs: string[] = [];
      for (let pass = 0; pass < b.passes; pass++) { set(`Block ${i + 1} von ${j.blocks.length}` + (b.passes > 1 ? `, Durchlauf ${pass + 1} von ${b.passes}` : ''), (i + pass / b.passes) / (j.blocks.length + 1)); const a = await b.ask(pr, { pass, signal: sg }); if (sg.aborted) throw new DOMException('Abgebrochen', 'AbortError'); try { const r = parseCandidates(a, j.blocks[i]!, len()); runs.push(r.candidates); probs.push(...r.problems); } catch (e: any) { if (!(e instanceof AnswerError)) throw e; probs.push(e.message); if (b.passes === 1) throw e; } }
      j = await storeBlock(j, i, b.passes > 1 ? consensus(runs) : runs[0] ?? [], probs); }
    set('Endrunde', 0.95); const f = await finale(v, j); let raw: string | null = null; if (b.passes === 1 && f.finalists.length > 1) raw = await b.ask(await finalePrompt(v, f), { pass: 0, signal: sg }); return applyFinale(v, j, f, raw);
  }); } finally { ac = null; autoState.value = null; b.done?.(); }
}
/** Kleine Einzelfragen (Meme-Texte, Kampagne): direkt beantworten, falls ein Gehirn verbunden ist. */
export async function askOnce(prompt: string): Promise<string | null> { if (settings.value.brain === 'bruecke') return null; const b = settings.value.brain === 'lokal' ? localBrain() : apiBrain(); try { await b.prepare?.(() => {}); return await b.ask(prompt, { pass: 0, signal: new AbortController().signal }); } finally { b.done?.(); } }
