import { del, get, put } from './db';
/** Dateien im privaten Speicher der App (OPFS). Rückfall: IndexedDB. */
async function dir(): Promise<FileSystemDirectoryHandle | null> { try { return await navigator.storage.getDirectory(); } catch { return null; } }
export async function readFile(name: string): Promise<File | null> {
  const d = await dir();
  if (d) { try { return await (await d.getFileHandle(name)).getFile(); } catch { /* evtl. in IndexedDB */ } }
  const b = await get('blobs', name); return b ? new File([b.blob], name, { type: b.blob.type }) : null;
}
export async function removeFile(name: string): Promise<void> { const d = await dir(); if (d) await d.removeEntry(name).catch(() => {}); await del('blobs', name); }
export async function writeFile(name: string, data: Blob): Promise<void> {
  const d = await dir();
  if (d) { try { const h = await d.getFileHandle(name, { create: true }); if ('createWritable' in h) { const w = await h.createWritable(); await w.write(data); await w.close(); return; } await d.removeEntry(name).catch(() => {}); } catch (e: any) { if (e?.name === 'QuotaExceededError') throw new Error('Der Speicher ist voll. Bitte unter „Mehr Optionen → Speicher“ aufräumen.'); } }
  await put('blobs', { id: name, blob: data }); // Safari vor 26 kann auf der Hauptseite nicht in OPFS schreiben
}
export async function listFiles(): Promise<{ name: string; size: number }[]> {
  const out: { name: string; size: number }[] = [], d = await dir();
  if (d) try { for await (const [name, h] of (d as any).entries()) if (h.kind === 'file') out.push({ name, size: (await h.getFile()).size }); } catch { /* nicht unterstützt */ }
  return out;
}
/** Als echte Datei bereitlegen: manche Apps können OPFS-Dateien nicht direkt übernehmen. */
export async function shareable(name: string, title: string, mime: string): Promise<File | null> {
  const f = await readFile(name); if (!f) return null;
  const base = title.normalize('NFKD').replace(/[^\p{L}\p{N} _-]/gu, '').trim().replace(/\s+/g, '_').slice(0, 60) || 'clip';
  return new File([await f.arrayBuffer()], `${base}.${mime.includes('webm') ? 'webm' : 'mp4'}`, { type: mime.split(';')[0] });
}
export function download(data: Blob | string, name: string, type = 'application/json'): void {
  const b = typeof data === 'string' ? new Blob([data], { type }) : data, u = URL.createObjectURL(b), a = document.createElement('a');
  a.href = u; a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);
}
/** iOS: Teilen-Menü (dort „In Dateien sichern“), sonst normaler Download. */
export async function saveFile(data: Blob | string, name: string, type = 'application/json'): Promise<void> {
  const f = new File([data], name, { type }), touch = navigator.maxTouchPoints > 1;
  if (touch && navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); return; } catch (e: any) { if (e?.name === 'AbortError') return; } }
  download(f, name);
}
