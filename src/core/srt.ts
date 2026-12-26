import type { Segment, Transcript, Word } from './types';
import { FORMAT_VERSION } from './types';
import { round } from './time';

const ts = (s: number) => {
  const ms = Math.max(0, Math.round(s * 1000));
  const p = (n: number, l = 2) => String(n).padStart(l, '0');
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`;
};
export const toSrt = (segs: Segment[]) => segs.map((s, i) => `${i + 1}\n${ts(s.start)} --> ${ts(s.end)}\n${s.text.trim()}\n`).join('\n');

/** Verteilt Wörter gleichmäßig nach Länge, wenn keine echten Wortzeiten da sind. */
export function spreadWords(text: string, start: number, end: number): Word[] {
  const ws = text.trim().split(/\s+/).filter(Boolean);
  const total = ws.reduce((a, w) => a + w.length + 1, 0) || 1;
  let t = start;
  return ws.map(w => { const d = (end - start) * (w.length + 1) / total; const r = { w, s: round(t, 3), e: round(t + d, 3) }; t += d; return r; });
}
export function parseSrt(input: string): Segment[] {
  const out: Segment[] = [];
  const re = /(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{1,3})[^\n]*\n([\s\S]*?)(?=\n\s*\n|\n*$(?![\s\S]))/g;
  const txt = input.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n') + '\n';
  for (const m of txt.matchAll(re)) {
    const g = m.slice(1, 9), at = (o: number) => +g[o]! * 3600 + +g[o + 1]! * 60 + +g[o + 2]! + +g[o + 3]!.padEnd(3, '0') / 1000;
    const start = at(0), end = at(4), text = m[9]!.replace(/<[^>]+>|\{\\[^}]*\}/g, '').replace(/\s+/g, ' ').trim();
    if (!text || end <= start) continue;
    out.push({ id: out.length, start, end, text, words: spreadWords(text, start, end) });
  }
  return out.sort((a, b) => a.start - b.start).map((s, i) => ({ ...s, id: i }));
}
export function transcriptFromSrt(srt: string, name: string, duration: number, language: string): Transcript {
  const segments = parseSrt(srt);
  if (!segments.length) throw new Error('In der Untertitel-Datei wurden keine Texte gefunden. Bitte eine SRT-Datei wählen.');
  return { version: FORMAT_VERSION, language, duration, model: 'srt-import', source: name, segments };
}
