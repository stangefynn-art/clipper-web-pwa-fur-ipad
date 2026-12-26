import { useState } from 'preact/hooks';
import type { Account, Clip, Platform, QueueItem, RenderRecord } from '../core/types';
import { uid } from '../core/defaults';
import { conflicts, postText } from '../core/queue';
import { regelcheck } from '../core/campaign';
import { del, put, settings, table } from '../data/db';
import { download, shareable } from '../data/files';
import { ask, act, copy, Modal, Note, toast, useAsync } from './kit';

export const PN: Record<Platform, string> = { tiktok: 'TikTok', youtube: 'YouTube' };
export const accs = () => [...table('accounts').value].sort((a, b) => a.order - b.order);
/** Datei vorab bereitlegen (nur wo ein einzelnes Video gezeigt wird, sonst kostet es zu viel Speicher). */
export function useShare(r: RenderRecord | null | undefined) { return useAsync(async () => r ? shareable(r.file, r.title, r.mime) : null, [r?.file, r?.title]); }
export async function shareFile(f: File | null | undefined): Promise<boolean> {
  if (!f) throw new Error('Das Video ist nicht mehr da. Vielleicht hat das iPad Speicher frei gemacht. Bitte neu erstellen.');
  if (navigator.canShare?.({ files: [f] })) for (let i = 0; i < 2; i++) try { await navigator.share({ files: [f] }); return true; } catch (e: any) {
    if (e?.name === 'AbortError') return false; console.warn('share', e);
    // iOS öffnet das Menü nur kurz nach dem Tippen. Hat das Laden zu lange gedauert, noch einmal tippen lassen.
    if (e?.name !== 'NotAllowedError' || i) break; if (!(await ask('Video ist bereit', 'Tippe noch einmal, dann öffnet sich das Teilen-Menü.', 'Jetzt teilen'))) return false;
  }
  download(f, f.name); toast('Teilen geht hier nicht, das Video wurde geladen.'); return true;
}
export const shareRender = async (r: RenderRecord) => shareFile(await shareable(r.file, r.title, r.mime));

/** Clip einem Konto zuweisen, mit Duplikat-Warnung. */
export async function assign(ids: string[], a: Account, at?: number): Promise<void> {
  let n = 0; for (const id of ids) { const c = table('clips').value.find(x => x.id === id); if (!c) continue; const x = conflicts(id, a, c.campaign_id, table('queue').value, table('posted').value, accs(), table('campaigns').value);
    if (x.length && !(await ask('Wirklich zuweisen?', <><b>{c.title}</b>{x.map(k => <p key={k.text}>{k.text}</p>)}</>, 'Trotzdem zuweisen'))) continue; const mine = table('queue').value.filter(q => q.account_id === a.id).sort((p, q) => p.order - q.order), item: QueueItem = { id: uid('q'), account_id: a.id, clip_id: id, when: null, text_variant: 0, campaign_id: c.campaign_id, order: 0 }; mine.splice(at ?? mine.length, 0, item); await put('queue', ...mine.map((q, i) => ({ ...q, order: i }))); n++; }
  if (n) toast(n === 1 ? `Zu ${a.name} hinzugefügt` : `${n} Clips zu ${a.name} hinzugefügt`);
}
/** Ins Protokoll eintragen. Nur nach ausdrücklicher Bestätigung aufrufen, die App rät nie. */
export async function markPosted(c: Clip, p: Platform, a: Account | null, title: string, x: QueueItem | undefined, minutes: number, dup: boolean): Promise<void> {
  const id = uid('p'), date = new Date().toISOString(); await put('posted', { id, clip_id: c.id, platform: p, account_id: a?.id ?? '', account: a?.name ?? 'ohne Konto', campaign_id: x ? x.campaign_id : c.campaign_id, date, title: title || c.title, ...(dup ? { duplicate_confirmed: true } : {}) });
  await put('performance', { id, posted_id: id, clip_id: c.id, views: 0, payout: 0, date, minutes_spent: minutes }); if (x) await del('queue', x.id); toast('Im Protokoll eingetragen');
}
const queued = (c: Clip, p: Platform) => table('queue').value.find(q => q.clip_id === c.id && table('accounts').value.some(a => a.id === q.account_id && a.platform === p));
const textFor = (c: Clip, p: Platform) => { const x = queued(c, p), k = x ? x.campaign_id : c.campaign_id; return postText(c, p, x?.text_variant ?? 0, table('campaigns').value.find(z => z.id === k)?.required_tags); };

/** Ein Tipp: Text kopieren, Teilen-Menü mit der passenden Version öffnen. iOS lässt nicht zu, TikTok oder YouTube darin vorzuwählen. */
export function SendButton({ c, p, r }: { c: Clip; p: Platform; r: RenderRecord }) {
  const [busy, setB] = useState(false), [sent, setS] = useState(false), done = table('posted').value.some(x => x.clip_id === c.id && x.platform === p);
  const send = act(async () => {
    const x = queued(c, p), camp = table('campaigns').value.find(k => k.id === (x ? x.campaign_id : c.campaign_id)), a = accs().find(k => k.id === x?.account_id) ?? { id: '', name: '', platform: p, handle: '', color: '', order: 0 }, warn = [...conflicts(c.id, a, camp?.id ?? null, table('queue').value, table('posted').value, accs(), table('campaigns').value, x?.id).map(k => k.text), ...(camp ? regelcheck(camp, c, r.duration, p).filter(k => k.level === 'fehler' && k.key !== 'plattform').map(k => k.text) : [])];
    if (warn.length && !(await ask('Trotzdem teilen?', [...new Set(warn)].map(t => <p key={t}>{t}</p>), 'Trotzdem teilen'))) return;
    // Kopieren muss vor dem Teilen starten: Das Teilen-Menü verbraucht den Tipp.
    const t = textFor(c, p), txt = p === 'youtube' ? t.title : t.body; setB(true); try { const cp = navigator.clipboard?.writeText(txt).then(() => true, () => false) ?? Promise.resolve(false); void cp.then(ok => toast(ok ? `${p === 'youtube' ? 'Titel' : 'Text'} kopiert. Wähle im Menü ${PN[p]}.` : `Wähle im Menü ${PN[p]}.`)); if (await shareRender(r)) setS(true); } finally { setB(false); }
  });
  return <><button class={'grow send ' + p} disabled={busy} onClick={send}>{busy ? 'Einen Moment …' : `An ${PN[p]}`}{done ? ' ✓' : ''}</button>{sent && <AfterShare c={c} p={p} close={() => setS(false)} />}</>;
}
function AfterShare({ c, p, close }: { c: Clip; p: Platform; close: () => void }) {
  const x = queued(c, p), as = accs().filter(a => a.platform === p), [aid, setA] = useState(x?.account_id ?? (as.length === 1 ? as[0]!.id : '')), t = textFor(c, p), a = as.find(k => k.id === aid) ?? null, dup = table('posted').value.some(k => k.clip_id === c.id && k.platform === p);
  return <Modal label="Ist der Clip online?" onClose={close}><div class="col" style="gap:16px"><h2>Ist der Clip auf {PN[p]} online?</h2><p>Die App kann das nicht sehen. Tippe erst auf „Ja“, wenn du ihn wirklich veröffentlicht hast.</p>
    <div class="row">{t.title && <button class="sm" onClick={() => copy(t.title, 'Titel kopiert')}>Titel kopieren</button>}<button class="sm" onClick={() => copy(t.body, 'Text kopiert')}>{t.title ? 'Beschreibung kopieren' : 'Text kopieren'}</button></div>
    {as.length > 0 && <label class="f">Auf welchem Konto?<select value={aid} onChange={e => setA(e.currentTarget.value)}><option value="">{as.length > 1 ? 'Bitte wählen' : 'Ohne Konto'}</option>{as.map(k => <option key={k.id} value={k.id}>{k.name}</option>)}</select></label>}{dup && <Note level="warnung">Dieser Clip steht für {PN[p]} schon im Protokoll. Mit „Ja“ wird er ein zweites Mal eingetragen.</Note>}
    <p class="mute small">Fehlt {PN[p]} im Menü? Wähle dort „Video sichern“ und nimm das Video in {PN[p]} aus Fotos.</p><div class="row" style="justify-content:flex-end"><button onClick={close}>Noch nicht</button><button class="primary" disabled={as.length > 1 && !a} onClick={act(async () => { await markPosted(c, p, a, t.title, x?.account_id === (a?.id ?? '') ? x : undefined, settings.value.hourly_minutes_default, dup); close(); })}>Ja, gepostet</button></div></div></Modal>;
}
