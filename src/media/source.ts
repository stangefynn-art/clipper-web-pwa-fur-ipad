import { signal } from '@preact/signals';
import type { VideoRecord } from '../core/types';
import { del, get, patch, put, settings, table } from '../data/db';
import { uid } from '../core/defaults';
import { media } from './remotes';
import { ffProbe } from './ffmpeg';

/** Offene Dateien dieser Sitzung. iOS erlaubt keinen dauerhaften Zugriff, daher evtl. neu wählen. */
const files = new Map<string, File>(), urls = new Map<string, string>();
export const openIds = signal<Set<string>>(new Set());
export const fileOf = (id: string) => files.get(id) ?? null;
export function urlOf(id: string): string | null { const f = files.get(id); if (!f) return null; let u = urls.get(id); if (!u) { u = URL.createObjectURL(f); urls.set(id, u); } return u; }
function remember(id: string, f: File) { const o = urls.get(id); if (o) URL.revokeObjectURL(o); urls.delete(id); files.set(id, f); openIds.value = new Set([...openIds.value, id]); }
/** Versucht, die Datei ohne Nachfrage wieder zu öffnen (nur wo der Browser Dateizugriffe speichert). */
export async function reopen(id: string, ask = false): Promise<File | null> {
  if (files.has(id)) return files.get(id)!; const h = (await get('handles', id))?.handle; if (!h) return null;
  try { let p = await h.queryPermission({ mode: 'read' }); if (p !== 'granted' && ask) p = await h.requestPermission({ mode: 'read' }); if (p !== 'granted') return null; const f = await h.getFile(); remember(id, f); return f; } catch { return null; }
}
export function reattach(v: VideoRecord, f: File): void {
  if (f.size !== v.size) throw new Error(`Das scheint ein anderes Video zu sein. Gesucht ist „${v.name}“. Wenn du es aus Fotos wählst, erstellt iOS manchmal eine neue Kopie – dann bitte die Datei aus „Dateien“ nehmen.`); remember(v.id, f);
}
const VIDEO = /\.(mp4|m4v|mov|mkv|webm|ts|mts|m2ts|avi|flv|wmv|mpe?g|3gp|ogv)$/i;
export const isVideoFile = (f: File) => f.type.startsWith('video/') || VIDEO.test(f.name);
export async function addVideo(f: File, handle?: any, extra: Partial<VideoRecord> = {}): Promise<VideoRecord> {
  const known = table('videos').value.find(v => v.name === f.name && v.size === f.size); if (known) { remember(known.id, f); return known; }
  let p: any; try { p = await media.call('probe', { file: f }); } catch (e) { console.warn('probe', e); const x = await ffProbe(f); p = { duration: x.duration, fps: x.fps, video: x.video ? { codec: x.video, width: x.width, height: x.height, canDecode: false } : null, audio: Array.from({ length: x.tracks }, () => ({ codec: x.audio })) }; }
  if (!p.video && !p.audio.length) throw new Error('In dieser Datei ist weder Bild noch Ton.'); if (!(p.duration > 0)) throw new Error('Die Länge des Videos ist nicht lesbar. Vielleicht ist die Datei unvollständig.');
  const v: VideoRecord = { id: uid('v'), name: f.name, size: f.size, last_modified: f.lastModified, type: f.type, duration: p.duration, width: p.video?.width ?? 0, height: p.video?.height ?? 0, fps: p.fps, video_codec: p.video?.codec ?? null, audio_codec: p.audio[0]?.codec ?? null, audio_tracks: p.audio.length, range: [0, p.duration], created_at: new Date().toISOString(), streamer: '', campaign_id: null, language: settings.value.language, analyzed_to: null, analysis_done: false, audio_track: 0, mic_track: null, queue_pos: Date.now(), ...extra };
  remember(v.id, f); await put('videos', v); if (handle) await put('handles', { id: v.id, handle }).catch(() => {}); return v;
}
export async function removeVideo(id: string): Promise<void> { files.delete(id); const u = urls.get(id); if (u) URL.revokeObjectURL(u); urls.delete(id); for (const t of ['videos', 'transcripts', 'signals', 'chat', 'brain', 'handles'] as const) await del(t, id); await del('clips', ...table('clips').value.filter(c => c.video_id === id && !table('renders').value.some(r => r.clip_id === c.id)).map(c => c.id)); }
export const updateVideo = (id: string, p: Partial<VideoRecord>) => patch('videos', id, p);
