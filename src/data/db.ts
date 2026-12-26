import { signal, type Signal } from '@preact/signals';
import type { Account, Campaign, Clip, Example, Folder, MusicFile, Performance, Posted, QueueItem, RenderRecord, Settings, Signals, Transcript, VideoRecord } from '../core/types';
import { DEFAULT_SETTINGS } from '../core/defaults';

/** Alle dauerhaften Daten. Jeder Eintrag hat eine `id`. */
export interface Tables {
  settings: Settings; videos: VideoRecord; transcripts: Transcript & { id: string }; signals: Signals & { id: string }; chat: { id: string; times: number[] };
  clips: Clip; renders: RenderRecord; campaigns: Campaign; accounts: Account; queue: QueueItem; posted: Posted; performance: Performance;
  examples: Example; folders: Folder; music: MusicFile; brain: BrainJob; kv: { id: string; value: any }; handles: { id: string; handle: any }; blobs: { id: string; blob: Blob };
}
export interface BrainJob { id: string; blocks: { index: number; start: number; end: number; answer: Clip['id'][] | null; problems: string[] }[]; found: import('../core/types').Candidate[]; stage: 'suche' | 'finale' | 'fertig'; hash: string }
export type Table = keyof Tables;
const TABLES: Table[] = ['settings', 'videos', 'transcripts', 'signals', 'chat', 'clips', 'renders', 'campaigns', 'accounts', 'queue', 'posted', 'performance', 'examples', 'folders', 'music', 'brain', 'kv', 'handles', 'blobs'];
const NAME = 'clipper', VERSION = 2;

let dbp: Promise<IDBDatabase> | null = null;
function open(): Promise<IDBDatabase> {
  return dbp ??= new Promise((res, rej) => {
    const r = indexedDB.open(NAME, VERSION);
    r.onupgradeneeded = () => { for (const t of TABLES) if (!r.result.objectStoreNames.contains(t)) r.result.createObjectStore(t, { keyPath: 'id' }); };
    r.onsuccess = () => { r.result.onversionchange = () => { r.result.close(); dbp = null; }; r.result.onclose = () => { dbp = null; }; res(r.result); };
    r.onerror = () => { dbp = null; rej(new Error('Der Speicher der App lässt sich nicht öffnen. Bist du im privaten Modus? Dann bitte einen normalen Tab benutzen.')); };
  });
}
async function run<T>(t: Table, mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest<T> | void): Promise<T> {
  const go = async () => { const db = await open(); return new Promise<T>((res, rej) => {
    const tx = db.transaction(t, mode), q = f(tx.objectStore(t));
    tx.oncomplete = () => res(q ? q.result : undefined as T);
    tx.onerror = tx.onabort = () => rej(tx.error?.name === 'QuotaExceededError' ? new Error('Der Speicher ist voll. Bitte unter „Mehr Optionen → Speicher“ aufräumen.') : tx.error ?? new Error('Speichern fehlgeschlagen'));
  }); };
  try { return await go(); } catch (e: any) { if (e?.name !== 'InvalidStateError') throw e; dbp = null; return go(); } // Safari trennt die Verbindung im Hintergrund
}
/** Safari im privaten Modus kann keine Blobs in IndexedDB ablegen. Dann werden sie als Rohdaten gespeichert und beim Lesen zurückverwandelt. */
async function pack(v: any): Promise<any> { const o = { ...v }; for (const k in o) if (o[k] instanceof Blob) o[k] = { __raw: await o[k].arrayBuffer(), type: o[k].type }; return o; }
function unpack<T>(v: T): T { if (v && typeof v === 'object') for (const k in v) { const x: any = v[k]; if (x?.__raw instanceof ArrayBuffer) (v as any)[k] = new Blob([x.__raw], { type: x.type }); } return v; }
async function store(t: Table, vs: any[]): Promise<void> {
  const save = (l: any[]) => run(t, 'readwrite', o => { for (const v of l) o.put(v); });
  try { await save(vs); } catch (e: any) { if (/voll/.test(e?.message ?? '') || !vs.some(v => Object.values(v).some(x => x instanceof Blob))) throw e; await save(await Promise.all(vs.map(pack))); }
}
const live = new Map<Table, Signal<any[]>>();
const loaded = new Map<Table, Promise<void>>();
/** Reaktive Liste einer Tabelle (lädt beim ersten Zugriff). */
export function table<T extends Table>(t: T): Signal<Tables[T][]> {
  let s = live.get(t);
  if (!s) { s = signal<any[]>([]); live.set(t, s); loaded.set(t, run<any[]>(t, 'readonly', o => o.getAll()).then(v => { s!.value = v.map(unpack); })); }
  return s;
}
export const ready = (...ts: Table[]) => Promise.all(ts.map(t => { table(t); return loaded.get(t); }));
export const get = <T extends Table>(t: T, id: string): Promise<Tables[T] | undefined> => run<any>(t, 'readonly', o => o.get(id)).then(unpack);
export const all = <T extends Table>(t: T): Promise<Tables[T][]> => run<any[]>(t, 'readonly', o => o.getAll()).then(l => l.map(unpack));
export async function put<T extends Table>(t: T, ...vs: Tables[T][]): Promise<void> {
  if (!vs.length) return;
  const s = live.get(t); if (s) { await loaded.get(t); const m = new Map(s.value.map(v => [v.id, v])); for (const v of vs) m.set(v.id, v); s.value = [...m.values()]; }
  await store(t, vs);
}
export async function del(t: Table, ...ids: string[]): Promise<void> {
  const s = live.get(t); if (s) { await loaded.get(t); s.value = s.value.filter(v => !ids.includes(v.id)); }
  await run(t, 'readwrite', o => { for (const i of ids) o.delete(i); });
}
/** Ändert einen Eintrag; Oberfläche sieht es sofort, gespeichert wird im selben Zug. */
export async function patch<T extends Table>(t: T, id: string, p: Partial<Tables[T]>): Promise<void> {
  const cur = live.has(t) ? table(t).value.find(v => v.id === id) : await get(t, id);
  if (cur) await put(t, { ...cur, ...p } as Tables[T]);
}
export const settings = signal<Settings>(DEFAULT_SETTINGS);
export async function loadSettings(): Promise<void> {
  const s = await get('settings', 'settings');
  if (s) settings.value = { ...DEFAULT_SETTINGS, ...s, safe: { ...DEFAULT_SETTINGS.safe, ...s.safe }, caption: { ...DEFAULT_SETTINGS.caption, ...s.caption }, max_length: { ...DEFAULT_SETTINGS.max_length, ...s.max_length } };
}
export async function saveSettings(p: Partial<Settings>): Promise<void> { settings.value = { ...settings.value, ...p }; await run('settings', 'readwrite', o => { o.put(settings.value); }); }
export const kvGet = async <T>(k: string): Promise<T | undefined> => (await get('kv', k))?.value;
export const kvSet = (k: string, value: any) => put('kv', { id: k, value });
/** Alles löschen (nur nach Rückfrage in der Oberfläche). */
export async function wipe(ts: Table[]): Promise<void> { for (const t of ts) { await run(t, 'readwrite', o => { o.clear(); }); const s = live.get(t); if (s) s.value = []; } }
