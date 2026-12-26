import { strFromU8, strToU8, unzipSync, zipSync } from 'fflate';
import type { Clip } from '../core/types';
import { FORMAT_VERSION } from '../core/types';
import { candidatesFile, metaFile, readCandidates, rejectedFile, selectionFile, sniffJson } from '../core/formats';
import { toSrt } from '../core/srt';
import { validateTranscript } from '../core/transcript';
import { validateSignals } from '../core/signals';
import { parseChat, chatSignal } from '../core/chat';
import { transcriptFromSrt } from '../core/srt';
import { clipFromCandidate } from '../core/defaults';
import { all, get, loadSettings, patch, put, saveSettings, settings, table, type Table } from './db';

/** Was in die Sicherung kommt. Bewusst nicht: API-Key (kv), große Videos, Dateizugriffe. */
export const BACKUP: Table[] = ['videos', 'transcripts', 'signals', 'chat', 'clips', 'campaigns', 'accounts', 'queue', 'posted', 'performance', 'examples', 'folders', 'brain'];
export async function makeBackup(): Promise<Blob> {
  const files: Record<string, Uint8Array> = {}, j = (n: string, o: any) => { files[n] = strToU8(JSON.stringify(o, null, 1)); }; const data: any = { clipper_backup: FORMAT_VERSION, created_at: new Date().toISOString(), tables: {} }; for (const t of BACKUP) data.tables[t] = await all(t); data.tables.settings = [settings.value];
  j('sicherung.json', data); const pick = (t: any) => data.tables[t]; j('campaigns.json', { version: 1, campaigns: pick('campaigns') }); j('posted.json', { version: 1, posted: pick('posted') }); j('performance.json', { version: 1, performance: pick('performance') }); j('accounts.json', { version: 1, accounts: pick('accounts') }); j('examples.json', { version: 1, examples: pick('examples') }); j('folders.json', { version: 1, folders: pick('folders') });
  for (const v of pick('videos')) { const d = 'videos/' + safe(v.name) + '_' + v.id + '/'; for (const [n, o] of Object.entries(await videoFiles(v.id))) files[d + n] = strToU8(o); }
  return new Blob([zipSync(files, { level: 6 }) as any], { type: 'application/zip' });
}
const safe = (s: string) => s.replace(/\.[^.]+$/, '').replace(/[^\p{L}\p{N}_-]+/gu, '_').slice(0, 50) || 'video';
/** Dateien eines Videos im Austauschformat des Desktop-Tools. */
export async function videoFiles(id: string): Promise<Record<string, string>> {
  const v = await get('videos', id), t = await get('transcripts', id), s = await get('signals', id), cs = (await all('clips')).filter(c => c.video_id === id), o: Record<string, string> = {}, j = (x: any) => JSON.stringify(x, null, 1), no = ({ id: _, ...r }: any) => r; if (!v) return o;
  o['meta.json'] = j(metaFile(v)); if (t) { o['transcript.json'] = j(no(t)); o['transcript.srt'] = toSrt(t.segments); } if (s) o['signals.json'] = j(no(s)); if (cs.length) { o['candidates.json'] = j(candidatesFile(v.name, cs)); o['rejected.json'] = j(rejectedFile(v.name, cs)); o['selection.json'] = j(selectionFile(v.name, cs)); } return o;
}
export async function videoZip(id: string): Promise<{ blob: Blob; name: string }> { const f = await videoFiles(id), v = (await get('videos', id))!; return { blob: new Blob([zipSync(Object.fromEntries(Object.entries(f).map(([k, x]) => [k, strToU8(x)]))) as any], { type: 'application/zip' }), name: safe(v.name) + '_daten.zip' }; }
export async function restoreBackup(f: Blob): Promise<number> {
  const b = new Uint8Array(await f.arrayBuffer()); let txt: string; if (b[0] === 0x50 && b[1] === 0x4b) { const z = unzipSync(b, { filter: x => x.name.endsWith('sicherung.json') }), k = Object.keys(z)[0]; if (!k) throw new Error('In dieser ZIP-Datei ist keine Sicherung (sicherung.json fehlt).'); txt = strFromU8(z[k]!); } else txt = strFromU8(b);
  let o: any; try { o = JSON.parse(txt); } catch { throw new Error('Die Datei ist beschädigt oder keine Sicherung.'); } if (!o.clipper_backup || typeof o.tables !== 'object') throw new Error('Das ist keine Sicherung dieser App.'); if (o.clipper_backup > FORMAT_VERSION) throw new Error('Die Sicherung stammt aus einer neueren Version. Bitte die App zuerst aktualisieren.');
  let n = 0; for (const t of BACKUP) { const r = (Array.isArray(o.tables[t]) ? o.tables[t] : []).filter((x: any) => x && typeof x.id === 'string'); table(t); await put(t, ...r); n += r.length; } const s = o.tables.settings?.[0]; if (s) { await saveSettings({ ...s, id: 'settings' }); await loadSettings(); } return n;
}
/** Zusatzdatei zu einem Video: SRT, Chat, transcript/signals/candidates.json oder eine ZIP davon. */
export async function importSide(videoId: string, f: File): Promise<string> {
  const v = await get('videos', videoId); if (!v) throw new Error('Video nicht gefunden.');
  if (/\.zip$/i.test(f.name)) { const z = unzipSync(new Uint8Array(await f.arrayBuffer())), msg: string[] = []; for (const [n, d] of Object.entries(z)) if (/(transcript|signals|candidates|rejected)\.json$/.test(n)) msg.push(await importSide(videoId, new File([d as any], n.split('/').at(-1)!))); if (!msg.length) throw new Error('In der ZIP-Datei wurde nichts Passendes gefunden.'); return msg.join(' '); }
  const txt = await f.text(); if (/\.(srt|vtt)$/i.test(f.name) || /-->/.test(txt.slice(0, 400))) { const t = transcriptFromSrt(txt.replace(/^WEBVTT.*\n/, '').replace(/^(\d{2}:\d{2}\.\d{3} --> )(\d{2}:\d{2}\.\d{3})/gm, (_, a, b) => `00:${a}00:${b}`), f.name, v.duration, v.language); await put('transcripts', { id: v.id, ...t }); await patch('videos', v.id, { analyzed_to: null, analysis_done: true }); return `Untertitel übernommen (${t.segments.length} Zeilen).`; }
  let o: any; try { o = JSON.parse(txt); } catch { throw new Error('Diese Datei kann die App nicht lesen. Erlaubt sind SRT und JSON.'); }
  switch (sniffJson(o)) {
    case 'chat': { const times = parseChat(o); await put('chat', { id: v.id, times }); const s = await get('signals', v.id); if (s) await put('signals', { ...s, chat: chatSignal(times, s.start, s.loudness_db.length) }); return `Chat übernommen (${times.length} Nachrichten).`; }
    case 'transcript': { const t = validateTranscript(o); await put('transcripts', { id: v.id, ...t }); await patch('videos', v.id, { analysis_done: true, analyzed_to: v.range[1] }); return 'Text übernommen.'; }
    case 'signals': await put('signals', { id: v.id, ...validateSignals(o) }); return 'Signale übernommen.';
    case 'candidates': { const cs = readCandidates(o), have = new Set((await all('clips')).map(c => c.id)), n: Clip[] = cs.map(c => clipFromCandidate({ ...c, id: have.has(c.id) ? c.id + '_' + Math.random().toString(36).slice(2, 5) : c.id }, v.id, c.rejected_reason ? { status: 'aussortiert', rejected_reason: c.rejected_reason } : {})); await put('clips', ...n); return `${n.length} Clips übernommen.`; }
    case 'sicherung': throw new Error('Das ist eine ganze Sicherung. Bitte unter „Mehr Optionen → Sicherung“ einlesen.');
    default: throw new Error('Der Inhalt dieser Datei ist unbekannt. Erlaubt sind Untertitel (SRT), Twitch-Chat und die Dateien des Desktop-Tools.');
  }
}
