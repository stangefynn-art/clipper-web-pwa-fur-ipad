import { describe, expect, it } from 'vitest';
import { run } from './scriptable-mock';
const FILE = '/lokal/clipper-widget-daten.json', step = (n: number) => Array.from({ length: 8 }, (_, i) => i < n);
const clip = (n: number, o: any = {}) => ({ id: 'c' + n, name: 'Clip ' + n, konto: 'a', plattform: 'TikTok', zeit: null, schritte: step(0), gepostet_am: null, ...o });
const store = (clips: any[], o: any = {}) => new Map([[FILE, JSON.stringify({ version: 1, vorlauf: 10, konten: [{ id: 'a', name: '@eins' }], kampagnen: [], clips, ...o })]]);
const data = (f: Map<string, string>) => JSON.parse(f.get(FILE)!), texts = (n: any): string[] => [n.kind === 'text' ? n.val : '', ...n.kids.flatMap(texts)].filter(Boolean), urls = (n: any): string[] => [n.url, ...n.kids.flatMap(urls)].filter(Boolean);
const show = async (clips: any[], now: string, family = 'large', o = {}) => { const r = await run({ family, now, files: store(clips, o) }); expect(r.logs).toEqual([]); return r.widget; };
const NOW = '2026-12-26T18:10';

describe('Widget: nächste Aktion', () => {
  it('ein fälliger Post geht vor, auch wenn er weiter hinten steht', async () => { const t = texts(await show([clip(1), clip(2, { zeit: '2026-12-26T18:30', schritte: step(4) })], NOW)); expect(t.slice(0, 3)).toEqual(['Jetzt posten', 'Clip 2', '18:30 auf @eins (TikTok)']); });
  it('meldet Überfälliges', async () => { expect(texts(await show([clip(1, { zeit: '2026-12-26T17:00' })], NOW))[0]).toBe('Überfällig'); });
  it('nennt sonst den ersten offenen Schritt in der Reihenfolge der Liste', async () => { expect(texts(await show([clip(5), clip(2)], NOW)).slice(0, 2)).toEqual(['Clip 5', 'Noch nicht geprüft']); });
  it('vorbereitete Videos warten, das nächste ist dran', async () => { expect(texts(await show([clip(1, { zeit: '2026-12-26T21:00', schritte: step(4) }), clip(2)], NOW))[0]).toBe('Clip 2'); });
  it('Alles erledigt, wenn nur noch morgen etwas ansteht', async () => { const t = texts(await show([clip(1, { zeit: '2026-12-27T18:30', schritte: step(4) })], NOW)); expect(t.slice(1, 3)).toEqual(['Alles erledigt', 'Nächster Post: morgen, 18:30']); });
  it('zählt die Videos des Tages', async () => { const t = texts(await show([clip(1, { schritte: step(8), gepostet_am: '2026-12-26T12:00' }), clip(2, { schritte: step(8), gepostet_am: '2026-12-25T12:00' }), clip(3), clip(4, { zeit: '2026-12-28T12:00' })], NOW)); expect(t).toContain('1 von 2 heute gepostet'); });
  it('hält einen Platz für die Frist frei und zeigt alle 8 Schritte', async () => { const w = await show([1, 2, 3, 4, 5].map(n => clip(n, { zeit: `2026-12-26T2${n - 1 > 3 ? 3 : n - 1}:00` })), NOW, 'large', { kampagnen: [{ id: 'k', name: 'Sommer', frist: '2026-12-28' }] }); expect(texts(w)).toContain('Frist: Sommer'); expect(urls(w).filter(u => u.includes('aktion=haken'))).toHaveLength(8); });
  it('alle Größen laufen auf allen Geräten, auch ohne Daten', async () => { for (const [pad, width, height] of [[true, 744, 1133], [true, 1024, 1366], [false, 320, 568], [false, 440, 956]] as const) for (const family of ['small', 'medium', 'large', 'extraLarge', 'accessoryInline', 'accessoryCircular', 'accessoryRectangular']) for (const files of [new Map<string, string>(), store([clip(1)])]) { const r = await run({ pad, width, height, family, files }); expect(r.logs).toEqual([]); expect(r.widget).toBeTruthy(); } });
});
describe('Widget: Abhaken', () => {
  const q = (an: string, schritt = '6') => ({ aktion: 'haken', clip: 'c1', schritt, an });
  it('hakt über den Link ab und nimmt zurück, doppelt tippen schadet nicht', async () => {
    const files = store([clip(1)]); for (let i = 0; i < 2; i++) await run({ files, query: q('1'), now: NOW }); expect(data(files).clips[0]).toMatchObject({ gepostet_am: NOW }); expect(data(files).clips[0].schritte[6]).toBe(true);
    await run({ files, query: q('0'), now: NOW }); expect(data(files).clips[0]).toMatchObject({ gepostet_am: null, schritte: step(0) }); });
  it('ein falscher Link ändert nichts', async () => { const files = store([clip(1)]); await run({ files, query: q('1', '99') }); await run({ files, query: { ...q('1'), clip: 'weg' } }); expect(data(files).clips[0].schritte).toEqual(step(0)); });
});
describe('Widget: Eingabe', () => {
  it('legt Video und Konto an, plant Erinnerungen', async () => {
    const files = new Map<string, string>(); let depth = 0;
    const r = await run({ files, now: NOW, answers: ['Mein Clip', 'Neues Konto …', 'kanal', new Date('2026-12-26T20:00')], ui: async t => { if (depth++) { await t.tap('Name:'); await t.tap('Konto:'); await t.tap('Plattform:'); await t.tap('Post-Zeit:'); await t.tap('Speichern'); } else await t.tap('Neues Video'); } });
    expect(r.logs).toEqual([]); expect(data(files).konten[0].name).toBe('@kanal'); expect(data(files).clips[0]).toMatchObject({ name: 'Mein Clip', plattform: 'YouTube', zeit: '2026-12-26T20:00', konto: data(files).konten[0].id });
    expect(r.pending.map((p: any) => [p.title, p.date.getHours() * 60 + p.date.getMinutes()])).toEqual([['In 10 Minuten posten', 1190], ['Jetzt posten', 1200], ['Noch nicht abgehakt', 1230]]); expect(r.pending[1].openURL).toMatch(/^scriptable:\/\/\/run\/Clipper-Widget\?aktion=clip&clip=/); });
  it('ändert die Reihenfolge, löscht und benennt Konten um', async () => {
    const files = store([clip(1), clip(2, { schritte: step(8) }), clip(3)]); await run({ files, query: { aktion: 'clip', clip: 'c3' }, ui: async t => { await t.tap('Weiter nach vorne'); } }); expect(data(files).clips.map((c: any) => c.id)).toEqual(['c3', 'c2', 'c1']);
    await run({ files, answers: [0], query: { aktion: 'clip', clip: 'c1' }, ui: async t => { await t.tap('Video löschen'); expect(t.titles()[0]).toContain('nicht mehr'); } }); expect(data(files).clips).toHaveLength(2);
    let d = 0; await run({ files, answers: [0, 'neu'], ui: async t => { if (d++) await t.tap('@eins'); else await t.tap('Konten'); } }); expect(data(files).konten[0].name).toBe('@neu'); });
  it('gepostete Videos erinnern nicht mehr, höchstens 60 Mitteilungen', async () => { expect((await run({ files: store([clip(1, { zeit: '2026-12-26T20:00', schritte: step(7) })]), now: NOW })).pending).toHaveLength(0); expect((await run({ files: store(Array.from({ length: 40 }, (_, i) => clip(i, { zeit: '2026-12-27T20:00' }))), now: NOW })).pending).toHaveLength(60); });
});
describe('Widget: Daten', () => {
  it('sichert und liest zurück, lehnt Fremdes ab', async () => {
    const files = store([clip(1), clip(2)]); const menu = (what: string) => { let d = 0; return async (t: any) => { if (d++) await t.tap(what); else await t.tap('Einstellungen'); }; }; const r = await run({ files, now: NOW, ui: menu('Daten sichern') }); expect(r.exported.n).toBe('clipper-widget-sicherung-2026-12-26.json');
    const neu = new Map([['/import.json', r.exported.s]]); await run({ files: neu, answers: [0], ui: menu('Sicherung einlesen') }); expect(data(neu).clips).toHaveLength(2);
    files.set('/import.json', '{"x":1}'); const f = await run({ files, answers: [0], ui: menu('Sicherung einlesen') }); expect(f.logs).toContain('Das hat nicht geklappt'); expect(data(files).clips).toHaveLength(2); });
  it('nimmt den vorigen Stand, wenn die Datei beschädigt ist', async () => { const files = store([clip(1)]); await run({ files, query: { aktion: 'haken', clip: 'c1', schritt: '0', an: '1' } }); files.set(FILE, '{kaputt'); expect(texts((await run({ files, family: 'large' })).widget)).toContain('Clip 1'); });
  it('Abgleich legt die Daten in iCloud, Ausschalten holt sie zurück', async () => { const files = store([clip(1)]); const tap = () => { let d = 0; return async (t: any) => { if (d++) await t.tap('abgleichen'); else await t.tap('Einstellungen'); }; }; await run({ files, answers: [0], ui: tap() }); expect(files.has('/icloud/clipper-widget-daten.json')).toBe(true);
    await run({ files, query: { aktion: 'haken', clip: 'c1', schritt: '0', an: '1' } }); expect(data(files).clips[0].schritte[0]).toBe(false); await run({ files, answers: [0], ui: tap() }); expect(data(files).clips[0].schritte[0]).toBe(true); });
});
