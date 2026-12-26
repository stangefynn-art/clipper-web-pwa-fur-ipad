import type { Clip, Folder, Platform, Posted, QueueItem, RenderRecord, Variant } from './types';
/** Ordnung für fertige Clips. „Für einen Kanal markiert“ heißt: Der Clip steht in dessen Warteschlange. Es gibt keine zweite Liste. */
export type ClipState = 'offen' | 'fertig' | 'vorgemerkt' | 'gepostet';
export interface LibData { renders: Pick<RenderRecord, 'clip_id' | 'variant'>[]; queue: Pick<QueueItem, 'clip_id' | 'account_id'>[]; posted: Pick<Posted, 'clip_id' | 'account_id'>[] }
export interface LibFilter { folder: string; state: '' | ClipState | 'ungepostet'; account: string; text: string; star: boolean; sort: 'neu' | 'note' | 'titel' }
export const NO_FOLDER = '-', DEFAULT_FILTER: LibFilter = { folder: '', state: '', account: '', text: '', star: false, sort: 'neu' };
export function clipState(id: string, d: LibData): ClipState { return d.posted.some(p => p.clip_id === id) ? 'gepostet' : d.queue.some(q => q.clip_id === id) ? 'vorgemerkt' : d.renders.some(r => r.clip_id === id) ? 'fertig' : 'offen'; }
type C = Pick<Clip, 'id' | 'title' | 'tags' | 'description' | 'score' | 'created_at' | 'folder_id' | 'star'>;
/** Ordner, den es nicht mehr gibt, zählt als „ohne Ordner“, damit kein Clip verschwindet. */
export const folderOf = (c: Pick<Clip, 'folder_id'>, fs: Pick<Folder, 'id'>[]) => c.folder_id && fs.some(f => f.id === c.folder_id) ? c.folder_id : null;
export function filterClips<T extends C>(cs: T[], f: LibFilter, fs: Folder[], d: LibData): T[] {
  const words = f.text.toLocaleLowerCase('de').split(/\s+/).filter(Boolean);
  return cs.filter(c => {
    const o = folderOf(c, fs); if (f.folder && (f.folder === NO_FOLDER ? o : o !== f.folder)) return false; if (f.star && !c.star) return false;
    if (f.state) { const s = clipState(c.id, d); if (f.state === 'ungepostet' ? s === 'gepostet' : s !== f.state) return false; }
    if (f.account && ![...d.queue, ...d.posted].some(x => x.clip_id === c.id && x.account_id === f.account)) return false;
    const t = [c.title, c.description, ...c.tags].join(' ').toLocaleLowerCase('de'); return words.every(w => t.includes(w));
  }).sort((a, b) => f.sort === 'titel' ? a.title.localeCompare(b.title, 'de') : f.sort === 'note' ? b.score - a.score : b.created_at.localeCompare(a.created_at));
}
/** Welche Version geht an welche Plattform? Die Meme-Version nur, wenn sie gerade gewählt ist. */
export const variantFor = (p: Platform, selected: Variant): Variant => selected === 'meme' ? 'meme' : p;
