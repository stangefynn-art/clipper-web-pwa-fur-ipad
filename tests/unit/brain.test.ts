import { describe, expect, it } from 'vitest';
import { AnswerError, extractJson, parseCandidates, parseFinal } from '../../src/brain/parse';
import { findPrompt, finalPrompt, makeBlocks } from '../../src/brain/prompts';
import { consensus, dedupe, groundCandidates, selectBest, totalScore } from '../../src/core/select';
import { DEFAULT_SETTINGS, clipFromCandidate, emptyCampaign, uid } from '../../src/core/defaults';
import { campaignFromText, parseCampaign, rankCampaign, regelcheck, earnings } from '../../src/core/campaign';
import { conflicts, plan, postText, suggest } from '../../src/core/queue';
import { buildIcs } from '../../src/core/ics';
import { candidatesFile, readCandidates, rejectedFile, selectionFile, sniffJson } from '../../src/core/formats';
import type { Account, Candidate, Performance, Posted, QueueItem, Transcript } from '../../src/core/types';
const raw = (o: any = {}) => ({ start: 100, end: 140, category: 'lustig', hook: 'Hook', punchline: 'P', punchline_t: 130, standalone: true, standalone_reason: 'klar', scores: { hook: 9, punchline: 9, clarity: 9, emotion: 8, shareability: 9 }, score: 9, reason: 'Gut.', titles: ['A', 'B', 'C'], hashtags: ['#x'], risks: [], ...o });
const cand = (o: any = {}): Candidate => ({ ...parseCandidates(JSON.stringify([raw()]), { start: 0, end: 9999 }, { min: 20, max: 60 }).candidates[0]!, id: uid('c'), ...o });
const R = { start: 0, end: 600 }, L = { min: 20, max: 60 };
describe('Antwort lesen', () => {
  const j = JSON.stringify({ candidates: [raw(), raw({ start: 200, end: 230 })] });
  it('mit Zaun, Text, Kommas, Kommentar, Umbruch im Text', () => {
    for (const s of [j, '```json\n' + j + '\n```', 'Hier ist es:\n' + j + '\nViel Spaß!', j.replace('"risks":[]}', '"risks":[],}'), j.replace('"Gut."', '"Gut.\nSehr {gut}"'), '<think>{"a":1}</think>' + j, '\uFEFF' + j]) expect(parseCandidates(s, R, L).candidates).toHaveLength(2);
  });
  it('typografische Anführungszeichen als Begrenzer, aber nicht im Text kaputt machen', () => {
    expect(extractJson('{“a”: “b”}')).toEqual({ a: 'b' }); expect(extractJson('{"a":"Er sagt „nein“ dazu",}')).toEqual({ a: 'Er sagt „nein“ dazu' });
  });
  it('rettet abgeschnittene Antworten', () => expect(parseCandidates(j.slice(0, -150), R, L).candidates).toHaveLength(1));
  it('lehnt Unbrauchbares verständlich ab', () => {
    for (const s of ['', 'Klar, mache ich!', '{"foo":1}', '{{{']) expect(() => parseCandidates(s, R, L)).toThrow(AnswerError);
    expect(parseCandidates('{"candidates":[]}', R, L).candidates).toEqual([]);
  });
  it('prüft jeden Eintrag streng', () => {
    const p = parseCandidates(JSON.stringify([raw({ start: 5000, end: 5040 }), raw({ end: 90 }), raw({ end: 400 }), raw({ scores: {} }), raw({ standalone: undefined }), 7, raw({ start: '1:40', end: '2:20' })]), R, L);
    expect(p.candidates).toHaveLength(1); expect(p.problems).toHaveLength(6); expect(p.candidates[0]!.start).toBe(100);
  });
  it('Finale: unbekannte und doppelte ids fallen weg', () => { expect(parseFinal('{"ranking":[{"id":"a","score":9,"keep":true},{"id":"zz","score":9},{"id":"a","score":1}]}', ['a', 'b'])).toEqual([{ id: 'a', score: 9, keep: true, reason: '' }]); expect(() => parseFinal('{"ranking":[{"id":"q"}]}', ['a'])).toThrow(/passt/); });
});
const T = (n: number): Transcript => ({ version: 1, language: 'de', duration: n * 10, model: '', source: '', segments: Array.from({ length: n }, (_, i) => ({ id: i, start: i * 10, end: i * 10 + 8, text: `Satz Nummer ${i} ist hier.`, words: ['Satz', 'Nummer', String(i), 'ist', 'hier.'].map((w, k) => ({ w, s: i * 10 + k * 1.6, e: i * 10 + k * 1.6 + 1.5 })) })) });
describe('Blöcke und Anfragen', () => {
  it('decken alles ab und überlappen', () => { for (const n of [5, 60, 130, 720]) { const b = makeBlocks(T(n), 9, 60); expect(b[0]!.start).toBe(0); expect(b.at(-1)!.end).toBeGreaterThanOrEqual(n * 10 - 2); for (let i = 1; i < b.length; i++) expect(b[i]!.start).toBeLessThanOrEqual(b[i - 1]!.end - 30); } expect(makeBlocks(T(720), 9, 60).length).toBeGreaterThan(12); });
  it('Anfrage enthält das ganze Transkript, Beispiele und Profil', () => { const t = T(60), b = makeBlocks(t, 9, 60), p = findPrompt(t, null, b[0]!, 2, { ...DEFAULT_SETTINGS, profile: 'Mag Katzen' }, [{ id: '1', good: true, text: 'Super Clip', note: 'mehr davon' }]); for (const x of ['[0.0-8.0] Satz Nummer 0', 'Mag Katzen', 'mehr davon', '"punchline_t"', 'ausschließlich']) expect(p).toContain(x); expect(finalPrompt([cand({ id: 'abc' })], t, 3, DEFAULT_SETTINGS, [])).toContain('id: abc'); });
});
describe('Auswahl', () => {
  const o = { min_score: 8, per_hour: 4, per_stream: 10, hours: 1, min_len: 20, max_len: 60 };
  it('erdet Zeiten im Transkript', () => { const g = groundCandidates([cand({ start: 102, end: 137 }), cand({ start: 5000, end: 5040 })], T(60), null, o); expect(g.ok).toHaveLength(1); expect(g.ok[0]!.start).toBeCloseTo(99.7); expect(g.ok[0]!.end).toBeGreaterThanOrEqual(138); expect(g.bad[0]!.rejected_reason).toMatch(/nicht vor/); });
  it('schwache Einzelnote zieht runter, Modell kann sich nicht hochloben', () => { expect(totalScore({ hook: 10, punchline: 10, clarity: 3, emotion: 10, shareability: 10 })).toBeLessThanOrEqual(6); expect(totalScore({ hook: 6, punchline: 6, clarity: 6, emotion: 6, shareability: 6 }, 10)).toBeLessThan(7); });
  it('Doppelte, Mindestnote, Verständlichkeit, Obergrenze', () => {
    const cs = [cand({ start: 0, end: 40, score: 9 }), cand({ start: 5, end: 42, score: 8.5 }), cand({ start: 100, end: 140, score: 7.9 }), cand({ start: 200, end: 240, score: 9.5, standalone: false }), ...[300, 400, 500, 600, 700].map(s => cand({ start: s, end: s + 30, score: 8.6 }))];
    const r = selectBest(cs, o); expect(r.best).toHaveLength(4); expect(r.rejected).toHaveLength(5); expect(r.rejected.every(x => x.rejected_reason)).toBe(true); expect(dedupe(cs).bad).toHaveLength(1);
  });
  it('Abwechslung schlägt knappen Vorsprung', () => { const r = selectBest([cand({ start: 0, end: 30, score: 9, category: 'lustig' }), cand({ start: 50, end: 80, score: 8.8, category: 'lustig' }), cand({ start: 100, end: 130, score: 8.6, category: 'Streit' })], { ...o, per_hour: 2 }); expect(r.best.map(c => c.category)).toEqual(['lustig', 'Streit']); });
  it('kurzer Ausschnitt bekommt mindestens einen Clip', () => expect(selectBest([cand()], { ...o, hours: 0.05 }).best).toHaveLength(1));
  it('Konsens straft Einzelmeinungen ab', () => { const c = consensus([[cand({ start: 0, end: 30 }), cand({ start: 100, end: 130 })], [cand({ start: 2, end: 31 })], []]); expect(c).toHaveLength(2); expect(c[0]!.score).toBeGreaterThan(c[1]!.score); });
});
describe('Kampagnen', () => {
  const txt = 'MegaStreamer Clipping\n$1.50 per 1,000 views\nBudget: $5k\n- Must use #mega and @megastreamer\n- No music\n15-60 sec\nDeadline 2027-01-31\nTikTok + YouTube Shorts\nhttps://drive.google.com/x';
  it('liest Text ohne KI', () => { const c = campaignFromText(txt, 'k'); expect(c).toMatchObject({ pay_per_1000: 1.5, budget: 5000, min_length: 15, max_length: 60, deadline: '2027-01-31', required_tags: ['#mega', '@megastreamer'], allowed_platforms: ['tiktok', 'youtube'], prepayment: false }); });
  it('liest Zahlen in beiden Schreibweisen', () => { const c = parseCampaign('{"name":"x","budget":"1.250,50 €","pay_per_1000":"$2.25","budget_left":"1,000"}', 'k', ''); expect([c.budget, c.pay_per_1000, c.budget_left]).toEqual([1250.5, 2.25, 1000]); });
  it('regelcheck', () => { const c = campaignFromText(txt, 'k'), cl = clipFromCandidate(cand(), 'v', { title: 'Hey', tags: ['#mega'] }); cl.effects.music_id = 'm'; const r = regelcheck(c, cl, 70, 'tiktok', new Date('2027-02-05')); const lv = (k: string) => r.find(x => x.key === k)?.level; expect([lv('laenge'), lv('tags'), lv('plattform'), lv('musik'), lv('frist')]).toEqual(['fehler', 'fehler', 'gut', 'fehler', 'fehler']); expect(r.find(x => x.key === 'tags')!.text).toContain('@megastreamer'); });
  it('Ranking: eigene Daten, Warnungen, abgelaufen', () => {
    const c = { ...campaignFromText(txt, 'k'), payout_proof: 'Screenshots' }, now = new Date('2027-01-01'), a = rankCampaign(c, [], [], 15, now); expect(a.per_hour).toBeGreaterThan(4); expect(a.per_hour).toBeLessThan(6.1); expect(a.warnings).toEqual([]);
    const pf: Performance[] = [1, 2, 3].map(i => ({ id: '' + i, posted_id: '', clip_id: '', views: 20000, payout: 10, date: '', minutes_spent: 30 })); expect(rankCampaign(c, pf, [], 15, now).per_hour).toBeGreaterThan(40); expect(earnings(pf)).toEqual({ payout: 30, minutes: 90, per_hour: 20 });
    const w = rankCampaign({ ...emptyCampaign('z'), prepayment: true, asks_credentials: true, deadline: '2026-01-01', pay_per_1000: 5 }, [], [], 15, now); expect(w.per_hour).toBe(0); expect(w.warnings).toHaveLength(5);
  });
});
describe('Konten', () => {
  const A = (id: string, platform: 'tiktok' | 'youtube', order = 0): Account => ({ id, name: id, platform, handle: '@' + id, color: '#f00', order }), accs = [A('t1', 'tiktok'), A('t2', 'tiktok', 1), A('y1', 'youtube')];
  const posted: Posted[] = [{ id: 'p', clip_id: 'c1', platform: 'tiktok', account_id: 't1', account: 't1', campaign_id: 'k1', date: '2026-12-01', title: '' }];
  it('Duplikat-Schutz je Plattform und Kampagne', () => { expect(conflicts('c1', accs[1]!, null, [], posted, accs)[0]!.kind).toBe('gepostet'); expect(conflicts('c1', accs[2]!, 'k1', [], posted, accs)).toEqual([]); expect(conflicts('c1', accs[2]!, 'k2', [], posted, accs)[0]!.kind).toBe('kampagne'); });
  it('Vorschlag verteilt ohne Doppelte', () => { const q = suggest([{ id: 'c1', campaign_id: null }, { id: 'c2', campaign_id: null }, { id: 'c3', campaign_id: null }], accs, [], posted, []); expect(q.filter(x => x.account_id === 'y1')).toHaveLength(3); expect(q.filter(x => x.clip_id === 'c1' && x.account_id !== 'y1')).toHaveLength(0); expect(new Set(q.map(x => x.account_id)).size).toBe(3); });
  it('Plan: nie in der Vergangenheit, Tageslimit, keine doppelten Zeiten', () => { const q: QueueItem[] = Array.from({ length: 5 }, (_, i) => ({ id: '' + i, account_id: 't1', clip_id: '' + i, when: null, text_variant: 0, campaign_id: null, order: i })), p = plan(q, accs, ['18:30', '12:15'], 2, new Date(2026, 11, 26, 13, 0)); expect(p.map(x => x.when)).toEqual(['2026-12-26T18:30', '2026-12-27T12:15', '2026-12-27T18:30', '2026-12-28T12:15', '2026-12-28T18:30']); });
  it('Texte: YouTube-Titel ≤ 100, Pflicht-Tags ergänzt', () => { const c = { title: 'ä'.repeat(120), titles: ['a', 'b', 'c'], description: 'Text', tags: ['#x'] }; expect([...postText(c, 'youtube', 0).title].length).toBe(100); expect(postText(c, 'tiktok', 1, ['#mega', '#X']).body).toBe('b\nText\n#x #mega'); });
  it('Kalender: Zeilen ≤ 75 Bytes, maskiert, CRLF', () => { const s = buildIcs([{ uid: 'a', start: '2026-12-27T12:15', title: 'Posten: „Öl, Feuer; und\nmehr“ ' + 'ü'.repeat(80) }, { uid: 'b', start: '2027-01-31', allDay: true, title: 'Frist' }]); for (const l of s.split('\r\n')) expect(new TextEncoder().encode(l).length).toBeLessThanOrEqual(75); expect(s).toContain('DTSTART:20261227T121500'); expect(s).toContain('DTSTART;VALUE=DATE:20270131'); expect(s.replace(/\r\n /g, '')).toContain('Öl\\, Feuer\\; und\\nmehr'); });
});
describe('Austauschformate', () => it('schreiben und lesen', () => {
  const a = clipFromCandidate(cand(), 'v', { status: 'ja' }), b = clipFromCandidate(cand(), 'v', { status: 'aussortiert', rejected_reason: 'zu lang' });
  const f = JSON.parse(JSON.stringify(candidatesFile('x.mp4', [a, b]))); expect(sniffJson(f)).toBe('candidates'); const r = readCandidates(f); expect(r).toHaveLength(1); expect(r[0]).toEqual({ ...f.candidates[0] }); expect(readCandidates(rejectedFile('x', [a, b]))[0]!.rejected_reason).toBe('zu lang'); expect(selectionFile('x', [a, b]).selection).toHaveLength(1);
}));
