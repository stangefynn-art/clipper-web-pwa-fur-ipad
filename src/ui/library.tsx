import { signal } from '@preact/signals';
import { useState } from 'preact/hooks';
import type { Clip, Folder } from '../core/types';
import { uid } from '../core/defaults';
import { DEFAULT_FILTER, filterClips, folderOf, NO_FOLDER, type LibFilter } from '../core/library';
import { del, patch, put, table } from '../data/db';
import { act, ask, Modal, toast } from './kit';
import { accs, assign, PN } from './share';

const COL = ['#3e63dd', '#30a46c', '#f76b15', '#8e4ec6', '#e5484d', '#0091a1'];
export const filter = signal<LibFilter>(DEFAULT_FILTER), picked = signal<string[] | null>(null);
const setF = (p: Partial<LibFilter>) => { filter.value = { ...filter.value, ...p }; };
export const folders = () => [...table('folders').value].sort((a, b) => a.order - b.order || a.name.localeCompare(b.name, 'de'));
const data = () => ({ renders: table('renders').value, queue: table('queue').value, posted: table('posted').value });
export const visible = (cs: Clip[]) => filterClips(cs, filter.value, folders(), data());
export const Dot = ({ c }: { c: string }) => <span aria-hidden="true" style={{ width: '12px', height: '12px', borderRadius: '50%', background: c, flex: 'none' }} />;
const newFolder = (): Folder => ({ id: uid('o'), name: '', color: COL[table('folders').value.length % COL.length]!, order: table('folders').value.length });

export function LibraryBar({ all, shown }: { all: Clip[]; shown: Clip[] }) {
  const f = filter.value, fs = folders(), as = accs(), [edit, setE] = useState<Folder | null>(null), [org, setO] = useState(false), n = (id: string) => all.filter(c => folderOf(c, fs) === id).length, sel = picked.value, cur = fs.find(x => x.id === f.folder), none = all.length - fs.reduce((a, x) => a + n(x.id), 0);
  const T = ({ id, children }: { id: string; children: any }) => <button class="sm" aria-pressed={f.folder === id} onClick={() => setF({ folder: id })}>{children}</button>;
  return <section class="card" aria-label="Ordner und Filter">
    <div class="tabs chips"><T id="">Alle <span class="num">{all.length}</span></T>{fs.map(x => <T id={x.id} key={x.id}><Dot c={x.color} />{x.name} <span class="num">{n(x.id)}</span></T>)}{fs.length > 0 && <T id={NO_FOLDER}>Ohne Ordner <span class="num">{none}</span></T>}<button class="sm ghost" onClick={() => setE(newFolder())}>+ Neuer Ordner</button></div>
    <div class="fields lib"><input type="search" aria-label="Clips suchen" placeholder="Suchen" value={f.text} onInput={e => setF({ text: e.currentTarget.value })} />
      <select aria-label="Stand" value={f.state} onChange={e => setF({ state: e.currentTarget.value as LibFilter['state'] })}><option value="">Jeder Stand</option><option value="offen">Noch nicht erstellt</option><option value="fertig">Fertig, noch ohne Kanal</option><option value="vorgemerkt">Vorgemerkt</option><option value="ungepostet">Noch nicht gepostet</option><option value="gepostet">Gepostet</option></select>
      {as.length > 0 && <select aria-label="Kanal" value={f.account} onChange={e => setF({ account: e.currentTarget.value })}><option value="">Alle Kanäle</option>{as.map(a => <option key={a.id} value={a.id}>{a.name} ({PN[a.platform]})</option>)}</select>}
      <select aria-label="Reihenfolge" value={f.sort} onChange={e => setF({ sort: e.currentTarget.value as LibFilter['sort'] })}><option value="neu">Neueste zuerst</option><option value="note">Beste Note zuerst</option><option value="titel">Nach Titel</option></select></div>
    <div class="row"><button class="sm" aria-pressed={f.star} onClick={() => setF({ star: !f.star })}>★ Favoriten</button>{cur && <button class="sm" onClick={() => setE(cur)}>Ordner ändern</button>}
      {!sel ? <button class="sm" onClick={() => { picked.value = []; }}>Mehrere auswählen</button> : <><b class="num">{sel.length} gewählt</b><button class="sm" onClick={() => { picked.value = shown.map(c => c.id); }}>Alle wählen</button><button class="sm primary" disabled={!sel.length} onClick={() => setO(true)}>Einordnen</button><button class="sm" onClick={() => { picked.value = null; }}>Auswahl beenden</button></>}</div>
    {edit && <FolderEdit f={edit} close={() => setE(null)} />}{org && sel && <Organize ids={sel} close={() => setO(false)} />}
  </section>;
}
function FolderEdit({ f, close, done }: { f: Folder; close: () => void; done?: (id: string) => void }) {
  const [v, set] = useState(f), known = table('folders').value.some(x => x.id === f.id);
  return <Modal label="Ordner" onClose={close}><form class="col" style="gap:16px" onSubmit={e => { e.preventDefault(); void act(async () => { const name = v.name.trim(); if (!name) throw new Error('Bitte gib dem Ordner einen Namen.'); if (table('folders').value.some(x => x.id !== v.id && x.name.toLowerCase() === name.toLowerCase())) throw new Error(`Einen Ordner „${name}“ gibt es schon.`); await put('folders', { ...v, name }); done?.(v.id); close(); })(); }}><h2>{known ? 'Ordner ändern' : 'Neuer Ordner'}</h2><label class="f">Name<input type="text" maxLength={40} placeholder="z. B. Lustig, Kampagne Mai" value={v.name} onInput={e => set({ ...v, name: e.currentTarget.value })} /></label><label class="f">Farbe<input type="color" value={v.color} onInput={e => set({ ...v, color: e.currentTarget.value })} /></label>
    <div class="row between">{known ? <button type="button" class="danger" onClick={act(async () => { if (!(await ask('Ordner löschen?', 'Nur der Ordner verschwindet. Die Clips darin bleiben erhalten und stehen dann unter „Ohne Ordner“.', 'Löschen', { danger: true }))) return; const cs = table('clips').value.filter(c => c.folder_id === f.id); await put('clips', ...cs.map(c => ({ ...c, folder_id: null }))); await del('folders', f.id); if (filter.value.folder === f.id) setF({ folder: '' }); close(); })}>Ordner löschen</button> : <button type="button" onClick={close}>Abbrechen</button>}<button class="primary">Speichern</button></div></form></Modal>;
}
/** Ordner und Kanäle für einen oder mehrere Clips. */
export function Organize({ ids, close }: { ids: string[]; close: () => void }) {
  const cs = table('clips').value.filter(c => ids.includes(c.id)), fs = folders(), as = accs(), q = table('queue').value, posted = table('posted').value, [edit, setE] = useState(false), all = (id: string | null) => cs.length > 0 && cs.every(c => folderOf(c, fs) === id);
  const move = (id: string | null) => act(async () => { await put('clips', ...table('clips').value.filter(c => ids.includes(c.id)).map(c => ({ ...c, folder_id: id }))); toast(id ? `In „${table('folders').value.find(x => x.id === id)?.name}“ gelegt` : 'Aus dem Ordner genommen'); })();
  return <Modal label="Einordnen" onClose={close}><div class="col" style="gap:16px"><h2>{cs.length === 1 ? cs[0]!.title : `${cs.length} Clips einordnen`}</h2>
    <h3>Ordner</h3><div class="row chips"><button class="sm" aria-pressed={all(null)} onClick={() => move(null)}>Kein Ordner</button>{fs.map(x => <button class="sm" key={x.id} aria-pressed={all(x.id)} onClick={() => move(x.id)}><Dot c={x.color} />{x.name}</button>)}<button class="sm ghost" onClick={() => setE(true)}>+ Neuer Ordner</button></div>
    <h3>Für welchen Kanal?</h3>{!as.length && <p class="mute">Noch kein Kanal da. <a href="#/konten">Konto anlegen</a></p>}
    <div class="col">{as.map(a => { const mine = q.filter(x => x.account_id === a.id && ids.includes(x.clip_id)), on = cs.length > 0 && cs.every(c => mine.some(x => x.clip_id === c.id)), n = cs.filter(c => posted.some(p => p.clip_id === c.id && p.account_id === a.id)).length; return <button key={a.id} style="justify-content:flex-start" aria-pressed={on} onClick={act(async () => { if (!on) return assign(ids.filter(i => !mine.some(x => x.clip_id === i)), a); if (mine.some(x => x.when) && !(await ask('Vormerkung entfernen?', 'Die geplante Uhrzeit geht dabei verloren.', 'Entfernen'))) return; await del('queue', ...mine.map(x => x.id)); })}><Dot c={a.color} /><span class="grow" style="text-align:left">{a.name} <span class="small">({PN[a.platform]})</span></span><span class="small">{on ? '✓ Vorgemerkt' : n ? (cs.length === 1 ? 'Gepostet' : `${n} gepostet`) : 'Vormerken'}</span></button>; })}</div>
    <button class="primary" onClick={close}>Fertig</button></div>{edit && <FolderEdit f={newFolder()} close={() => setE(false)} done={id => void move(id)} />}</Modal>;
}
export const toggleStar = (c: Clip) => patch('clips', c.id, { star: !c.star });
