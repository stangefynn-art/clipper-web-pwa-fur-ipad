import { describe, expect, it } from 'vitest';
import { fmt, parseTime, fmtDuration } from '../../src/core/time';
import { parseSrt, toSrt, transcriptFromSrt } from '../../src/core/srt';
import { cleanWords, wordsToSegments, validateTranscript } from '../../src/core/transcript';
import { snapRange, snapToWord, iou, LEAD } from '../../src/core/snap';
import { classifyLink, computerCommand } from '../../src/core/links';
import { chatSignal, parseChat } from '../../src/core/chat';
import { clipParts, makeEdl, mapWords, outToSrc, srcToOut, trimPauses } from '../../src/core/edl';
import { buildPages, censor, isProfane, layoutPage, retimeWords } from '../../src/core/captions';
import { buildSpec, cropTo, DEFAULT_REGIONS, smoothTrack, zoomAt, TEMPLATES } from '../../src/core/layout';
import { edgeSilence, qcLevel, qcReport } from '../../src/core/qc';
import { emptySignals, energyVad, finishSignals, hintsFor, packRegions, secondFeatures, validateSignals } from '../../src/core/signals';
import type { Transcript, Word } from '../../src/core/types';

export const mk = (sents: [number, number, string][]): Transcript => ({ version: 1, language: 'de', duration: 1000, model: 't', source: 't', segments: sents.map(([start, end, text], id) => { const w = text.split(' '), d = (end - start) / w.length; return { id, start, end, text, words: w.map((x, i) => ({ w: x, s: start + i * d, e: start + (i + 1) * d })) }; }) });
const W = (s: string, t0 = 0, d = 0.3): Word[] => s.split(' ').map((w, i) => ({ w, s: t0 + i * d, e: t0 + (i + 1) * d }));

describe('Zeit', () => {
  it('formatiert und liest', () => {
    expect(fmt(3723)).toBe('1:02:03'); expect(fmt(59.96, true)).toBe('1:00.0'); expect(fmt(65.25, true)).toBe('1:05.3');
    for (const [a, b] of [['1:02:03,5', 3723.5], ['62', 62], ['1h2m3s', 3723], ['2:05', 125], ['12.5s', 12.5]] as const) expect(parseTime(a)).toBe(b);
    for (const x of ['', 'abc', '1:2:3:4', ':5']) expect(parseTime(x)).toBeNull();
    expect(fmtDuration(3599 * 2 + 1)).toBe('2 Std.');
  });
});
describe('SRT', () => {
  it('läuft im Kreis', () => {
    const t = mk([[1, 3.25, 'Hallo Welt.'], [4, 5, 'Zweiter Satz']]), b = parseSrt(toSrt(t.segments));
    expect(b.map(s => [s.start, s.end, s.text])).toEqual([[1, 3.25, 'Hallo Welt.'], [4, 5, 'Zweiter Satz']]);
    expect(b[0]!.words).toHaveLength(2); expect(b[0]!.words[1]!.e).toBeCloseTo(3.25);
  });
  it('verträgt Windows-Zeilen, BOM, Formatierung, mehrere Zeilen', () => {
    const s = parseSrt('\uFEFF1\r\n00:00:01,000 --> 00:00:02,500 X1:0\r\n<i>Hallo</i>\r\ndu\r\n\r\n2\r\n01:00:00.5 --> 01:00:01.0\r\nEnde');
    expect(s.map(x => x.text)).toEqual(['Hallo du', 'Ende']); expect(s[1]!.start).toBe(3600.5);
  });
  it('meldet leere Dateien', () => expect(() => transcriptFromSrt('nix', 'a', 1, 'de')).toThrow(/keine Texte/));
});
describe('Transkript', () => {
  it('trennt Sätze an Satzzeichen und Pausen', () => {
    const w = [...W('Das ist gut. Oder nicht'), ...W('Neuer Teil', 5)];
    expect(wordsToSegments(w).map(s => s.text)).toEqual(['Das ist gut.', 'Oder nicht', 'Neuer Teil']);
  });
  it('entfernt Erfindungen und Schleifen, hält Zeiten aufsteigend', () => {
    expect(cleanWords(W('Untertitel der Amara.org-Community'), 0, 9)).toEqual([]);
    expect(cleanWords(W('Vielen Dank fürs Zuschauen.'), 0, 9)).toEqual([]);
    expect(cleanWords(W('Vielen Dank fürs Zuschauen heute Leute'), 0, 9)).toHaveLength(6);
    expect(cleanWords(W('ja ja ja ja ja ja ja gut'), 0, 9).map(w => w.w)).toEqual(['ja', 'gut']);
    const c = cleanWords([{ w: 'a', s: 1, e: 5 }, { w: 'b', s: 0.5, e: 0.6 }, { w: 'c', s: 2, e: NaN }], 0, 9);
    for (let i = 1; i < c.length; i++) { expect(c[i]!.s).toBeGreaterThanOrEqual(c[i - 1]!.s); expect(c[i - 1]!.e).toBeLessThanOrEqual(c[i]!.s + 0.021); }
  });
  it('liest fremde Wortfelder', () => expect(validateTranscript({ segments: [{ start: 0, end: 1, text: 'x', words: [{ word: ' x', start: 0, end: 1 }] }] }).segments[0]!.words[0]).toEqual({ w: 'x', s: 0, e: 1 }));
});
describe('Clip-Grenzen', () => {
  const t = mk([[0, 4, 'Vorher war etwas.'], [10, 14, 'Also pass auf.'], [14.5, 25, 'Dann ist das hier passiert Leute.'], [25.5, 33, 'Und dann fällt er um.'], [36, 40, 'Haha oh nein.'], [47, 60, 'Nächstes Thema ist langweilig.']]);
  const o = { min: 20, max: 60, duration: 1000 };
  it('rastet auf Satzanfang und Satzende ein', () => {
    const r = snapRange(t, 11.2, 37, o)!; expect(r.start).toBeCloseTo(10 - LEAD); expect(r.end).toBeGreaterThanOrEqual(40); expect(r.end).toBeLessThan(47);
  });
  it('verlängert zu kurze und kürzt zu lange', () => {
    const a = snapRange(t, 25.5, 30, o)!; expect(a.end - a.start).toBeGreaterThanOrEqual(20);
    const b = snapRange(t, 0, 60, { ...o, max: 32 })!; expect(b.end - b.start).toBeLessThanOrEqual(32.5);
  });
  it('schneidet nie in den vorherigen Satz', () => { const r = snapRange(t, 14.6, 40, o)!; expect(r.start).toBeGreaterThanOrEqual(14); });
  it('rastet auf Wörter ein', () => { expect(snapToWord(t.segments[1]!.words, 10.15, 'start')).toBeCloseTo(9.94); expect(snapToWord(t.segments[1]!.words, 12, 'start', 0.01)).toBe(12); });
  it('Überlappung', () => { expect(iou({ start: 0, end: 10 }, { start: 5, end: 15 })).toBeCloseTo(1 / 3); expect(iou({ start: 0, end: 1 }, { start: 2, end: 3 })).toBe(0); });
});
describe('Links', () => {
  it('erkennt Quellen', () => {
    expect(classifyLink('https://youtu.be/abc123?t=5')).toMatchObject({ kind: 'youtube', id: 'abc123' });
    expect(classifyLink('schau https://www.youtube.com/watch?v=XyZ')).toMatchObject({ kind: 'youtube', id: 'XyZ' });
    expect(classifyLink('https://www.twitch.tv/videos/123456?filter=x')).toMatchObject({ kind: 'twitch_vod', id: '123456' });
    expect(classifyLink('https://clips.twitch.tv/Foo-Bar')).toMatchObject({ kind: 'twitch_clip', id: 'Foo-Bar' });
    expect(classifyLink('https://www.dropbox.com/s/x/v.mp4?dl=0').direct).toContain('dl=1');
    expect(classifyLink('https://notyoutube.com/a').kind).toBe('datei'); expect(classifyLink('hallo').kind).toBe('ungueltig');
  });
  it('baut sichere Befehle', () => {
    const c = computerCommand(classifyLink('https://www.youtube.com/watch?v=a$(rm)`x`'), 60, 125);
    expect(c).toContain('*1:00-2:05'); expect(c.replace(/^yt-dlp -f "[^"]+"/, '')).not.toMatch(/[$`]/);
    expect(computerCommand(classifyLink('https://twitch.tv/videos/99'), 10, 20)).toMatch(/--id 99 -b 10s -e 20s[\s\S]*chatdownload/);
  });
});
describe('Chat', () => it('zählt mit Reaktionszeit', () => {
  const t = parseChat({ comments: Array.from({ length: 20 }, () => ({ content_offset_seconds: 14.5 })) }), s = chatSignal(t, 0, 20);
  expect(s.indexOf(Math.max(...s))).toBeGreaterThanOrEqual(8); expect(s[10]).toBeGreaterThan(3); expect(() => parseChat({})).toThrow();
}));
describe('Schnittliste', () => {
  const e = makeEdl([{ s: 30, e: 32 }, { s: 10, e: 20 }, { s: 25, e: 35 }]);
  it('rechnet Zeiten um', () => { expect(e.duration).toBe(22); expect(outToSrc(e, 1)).toBe(31); expect(outToSrc(e, 2)).toBe(10); expect(outToSrc(e, 12.5)).toBe(25.5); expect(srcToOut(e, 31)).toBe(1); expect(srcToOut(e, 31, 1)).toBe(18); expect(srcToOut(e, 5)).toBeNull(); });
  it('Wörter erscheinen im Teaser und im Clip', () => expect(mapWords(e, [{ w: 'x', s: 30.5, e: 31 }]).map(w => w.s)).toEqual([0.5, 17.5]));
  it('kürzt nur lange Pausen', () => { const p = trimPauses([{ s: 0, e: 10 }], [{ w: 'a', s: 0.2, e: 1 }, { w: 'b', s: 4, e: 5 }, { w: 'c', s: 5.3, e: 9 }]); expect(p).toEqual([{ s: 0, e: 1.175 }, { s: 3.825, e: 10 }]); });
  it('Teile folgen Start und Ende', () => expect(clipParts({ start: 1, end: 9, parts: [{ s: 2, e: 4 }, { s: 6, e: 8 }] })).toEqual([{ s: 1, e: 4 }, { s: 6, e: 9 }]));
});
describe('Untertitel', () => {
  const m = (t: string, s: number) => [...t].length * s * 0.55;
  it('Tafeln: Reihenfolge, Länge, kein Überlappen', () => {
    const p = buildPages(W('Das hier ist ein ziemlich langer Satz mit sehr vielen Wörtern drin. Und noch einer.')); expect(p.flatMap(x => x.words)).toHaveLength(15);
    for (let i = 1; i < p.length; i++) expect(p[i - 1]!.e).toBeLessThanOrEqual(p[i]!.s + 1e-9);
  });
  it('höchstens 2 Zeilen, auch bei langen Wörtern', () => { for (const s of ['Donaudampfschifffahrtsgesellschaftskapitän fährt weg', 'a b c d e f g h i j k l m n o p q r s t']) { const r = layoutPage(m, s.split(' '), 600, 70); expect(r.lines.length).toBeLessThanOrEqual(2); expect(r.lines.flat()).toHaveLength(s.split(' ').length); } });
  it('zensiert', () => { expect(censor('Scheiße,')).toBe('S******,'); expect(isProfane('SCHEISSE!', ['scheisse'])).toBe(true); expect(isProfane('Hurentest', ['bitch'])).toBe(false); });
  it('behält Zeiten beim Bearbeiten', () => {
    const o = W('Ich habe das Spiel gewonen heute'), r = retimeWords(o, 'Ich habe das große Spiel gewonnen heute');
    expect(r.map(w => w.w).join(' ')).toBe('Ich habe das große Spiel gewonnen heute'); expect(r.at(-1)).toEqual(o.at(-1)); expect(r[4]).toEqual(o[3]);
    for (let i = 1; i < r.length; i++) expect(r[i]!.s).toBeGreaterThanOrEqual(r[i - 1]!.s - 1e-3); expect(retimeWords(o, '')).toEqual([]);
  });
});
describe('Bildaufteilung', () => {
  it('jeder Ausschnitt bleibt im Bild und unverzerrt', () => {
    for (const [sw, sh] of [[1920, 1080], [1080, 1920], [1440, 1080]] as const) for (const t of TEMPLATES) for (const v of ['tiktok', 'meme'] as const) for (const l of ['A', 'B'] as const) for (const p of buildSpec(t.id, v, sw, sh, DEFAULT_REGIONS, l).panels) {
      expect(p.src.x).toBeGreaterThanOrEqual(-1e-9); expect(p.src.y).toBeGreaterThanOrEqual(-1e-9); expect(p.src.x + p.src.w).toBeLessThanOrEqual(1 + 1e-9); expect(p.src.y + p.src.h).toBeLessThanOrEqual(1 + 1e-9);
      expect(p.src.w * sw / (p.src.h * sh) / (p.dst.w / p.dst.h)).toBeCloseTo(1, 2);
    }
  });
  it('Ausschnitt, Zoom, ruhige Kamera', () => {
    expect(cropTo({ x: 0, y: 0, w: 1, h: 1 }, 1920, 1080, 9 / 16, 0, 0.5).x).toBe(0); expect(zoomAt([5], 4)).toBe(1); expect(zoomAt([5], 5.3)).toBeCloseTo(1.18);
    const s = smoothTrack(Array.from({ length: 20 }, (_, i) => ({ t: i / 2, x: 0.5 + (i % 2 ? 0.02 : -0.02) }))); expect(Math.max(...s.map(p => p.x)) - Math.min(...s.map(p => p.x))).toBeLessThan(0.01);
  });
});
describe('Qualitätsprüfung', () => {
  const ok = { variant: 'tiktok' as const, width: 1080, height: 1920, duration: 30, expected: 30, has_audio: true, lufs: -14.2, target_lufs: -14, silent_start: 0, silent_end: 0, dark_start: false, dark_end: false, caption_box: { x: 100, y: 1200, w: 700, h: 200 }, safe: { top: 160, bottom: 480, left: 60, right: 160 }, max_length: 60, codec: 'avc1.640028', captions_expected: true };
  it('gut / Warnung / Fehler', () => {
    expect(qcLevel(qcReport(ok))).toBe('gut'); expect(qcLevel(qcReport({ ...ok, caption_box: { x: 100, y: 1300, w: 700, h: 200 } }))).toBe('warnung');
    expect(qcLevel(qcReport({ ...ok, has_audio: false }))).toBe('fehler'); expect(qcLevel(qcReport({ ...ok, lufs: -Infinity }))).toBe('fehler'); expect(qcLevel(qcReport({ ...ok, duration: 12 }))).toBe('fehler');
  });
  it('Stille am Rand', () => { const x = new Float32Array(16000); for (let i = 8000; i < 12000; i++) x[i] = Math.sin(i); const r = edgeSilence(x, 16000); expect(r.start).toBeCloseTo(0.5, 1); expect(r.end).toBeCloseTo(0.25, 1); });
});
describe('Signale', () => {
  const rate = 16000, x = new Float32Array(rate * 20); let seed = 1; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647 * 2 - 1;
  for (let i = 0; i < x.length; i++) { const t = i / rate; x[i] = 0.001 * rnd(); if (t > 5 && t < 9) x[i]! += 0.05 * Math.sin(2 * Math.PI * 200 * t); if (t > 12 && t < 15) x[i]! += 0.4 * rnd() * Math.max(0, Math.sin(2 * Math.PI * 4.5 * t)); }
  it('Energie-VAD findet Sprache', () => { const v = energyVad(x, rate); expect(v[0]!.s).toBeGreaterThan(4.5); expect(v[0]!.s).toBeLessThan(5.1); });
  it('Sprung und Lachen', () => {
    const f = secondFeatures(x, rate, [{ s: 5, e: 9 }]), s = finishSignals({ ...emptySignals(0), ...f }, [{ w: 'a', s: 5.1, e: 5.2 }]); expect(s.loudness_db).toHaveLength(20);
    expect(s.jump_db[12]).toBeGreaterThan(15); expect(s.laugh[13]).toBeGreaterThan(0.5); expect(s.laugh[6]).toBeLessThan(0.3); expect(s.words_per_sec[5]).toBe(1); expect(s.pause[4]).toBe(5); expect(hintsFor(s, 12, 14)).toMatch(/laut.*Lachen/);
    expect(validateSignals(JSON.parse(JSON.stringify(s))).laugh).toEqual(s.laugh);
  });
  it('Stücke ≤ 28 s', () => { const p = packRegions([{ s: 0, e: 70 }, { s: 71, e: 72 }, { s: 90, e: 95 }]); for (const r of p) expect(r.e - r.s).toBeLessThanOrEqual(28); expect(p.at(-1)).toEqual({ s: 90, e: 95 }); expect(p.reduce((a, r) => a + r.e - r.s, 0)).toBeGreaterThanOrEqual(76); });
});

describe('Lücken im Text', () => {
  const W = (w: string, s: number, e: number) => ({ w, s, e });
  it('findet Sprache ohne Text und setzt Nachgehörtes richtig ein', async () => {
    const { missedRegions, fillWords } = await import('../../src/core/transcript');
    const ws = [W('a', 0, 1), W('b', 1, 2), W('z', 10, 12)], gaps = missedRegions(ws, [{ s: 0, e: 2 }, { s: 4, e: 8 }, { s: 8.5, e: 9 }, { s: 10, e: 12 }]);
    expect(gaps).toEqual([{ s: 4, e: 8 }]);
    expect(fillWords(ws, [W('c', 4, 5), W('d', 5, 7)]).map(w => w.w).join('')).toBe('abcdz'); expect(fillWords(ws, [])).toBe(ws);
  });
});

describe('Vollständig abhören', () => {
  it('hört weiter, wenn das Modell nach dem ersten Satz aufhört', async () => {
    const { listen } = await import('../../src/core/listen'), calls: number[] = [];
    const ws = await listen({ s: 0, e: 20 }, [{ s: 0, e: 4 }, { s: 6, e: 10 }, { s: 12, e: 19 }], async s => { calls.push(s); return s < 1 ? [{ w: 'a', s: 0, e: 4 }] : s < 8 ? [{ w: 'b', s: 6, e: 10 }] : s < 15 ? [{ w: 'c', s: 12, e: 18.5 }] : []; });
    expect(ws.map(w => w.w)).toEqual(['a', 'b', 'c']); expect(calls.length).toBe(3);
  });
  it('bleibt bei Stille oder ohne Fortschritt nicht hängen', async () => { const { listen } = await import('../../src/core/listen'); let n = 0; await listen({ s: 0, e: 20 }, [{ s: 0, e: 20 }], async () => { n++; return []; }); expect(n).toBeLessThan(4); n = 0; await listen({ s: 0, e: 20 }, [{ s: 0, e: 20 }], async s => { n++; return [{ w: 'x', s, e: s + 0.1 }]; }); expect(n).toBeLessThan(4); });
});
