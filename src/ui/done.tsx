import { useEffect, useState } from 'preact/hooks';
import type { RenderRecord, Variant } from '../core/types';
import { qcLevel } from '../core/qc';
import { postText } from '../core/queue';
import { fmtBytes, fmtDuration } from '../core/time';
import { clipParts } from '../core/edl';
import { patch, table } from '../data/db';
import { download, readFile, shareable } from '../data/files';
import { cancelRender, deleteRender, enqueue, keyOf, renderErrors, renderQueue, renderState } from '../media/render';
import { caps, estimate, renderRoute, routeLabel } from '../media/capabilities';
import { openIds } from '../media/source';
import { act, ask, Bar, copy, info, Modal, Note, Page, Pill, toast, useAsync } from './kit';
import { Reattach } from './home';

export const VNAME: Record<Variant, string> = { tiktok: 'TikTok', youtube: 'Shorts', meme: 'Meme' };
export function Sheet({ r, class: c = 'thumb' }: { r: RenderRecord; class?: string }) { const [u, set] = useState<string | null>(null); useEffect(() => { if (!r.sheet) return; const x = URL.createObjectURL(r.sheet); set(x); return () => URL.revokeObjectURL(x); }, [r.sheet]); return u ? <img class={c} src={u} alt={`Bilder aus „${r.title}“`} /> : <div class={c} />; }
/** Datei vorab bereitlegen: iOS öffnet das Teilen-Menü nur direkt nach dem Tippen. */
export function useShare(r: RenderRecord | null | undefined) { return useAsync(async () => r ? shareable(r.file, r.title, r.mime) : null, [r?.file, r?.title]); }
export async function shareFile(f: File | null | undefined): Promise<boolean> {
  if (!f) throw new Error('Das Video ist nicht mehr da. Vielleicht hat das iPad Speicher frei gemacht. Bitte neu erstellen.');
  if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); return true; } catch (e: any) { if (e?.name === 'AbortError') return false; console.warn('share', e); } }
  download(f, f.name); toast('Teilen geht hier nicht, das Video wurde geladen.'); return true;
}
export function DonePage() {
  const clips = table('clips').value, renders = table('renders').value, yes = clips.filter(c => c.status === 'ja' || renders.some(r => r.clip_id === c.id)).sort((a, b) => +new Date(b.created_at) - +new Date(a.created_at) || b.score - a.score), st = renderState.value, q = renderQueue.value, c = caps.value, miss = yes.filter(x => x.status === 'ja' && !renders.some(r => r.clip_id === x.id)), need = [...new Set(miss.map(x => x.video_id))].map(i => table('videos').value.find(v => v.id === i)).filter(v => v && !openIds.value.has(v.id)), route = c && renderRoute(c), sec = miss.reduce((a, x) => a + clipParts(x).reduce((s, p) => s + p.e - p.s, 0), 0) * 2;
  return <Page title="Fertig und Teilen" right={<a class="btn sm" href="#/konten">Konten</a>}>
    {need.map(v => <Reattach v={v!} key={v!.id} />)}
    {st && <section class="card"><h2>{table('clips').value.find(x => x.id === st.clip)?.title} <span class="mute">({VNAME[st.variant]})</span></h2><Bar p={st.p} /><p>{st.step}{st.route ? ` · ${routeLabel[st.route]}` : ''}{st.eta != null ? ` · noch etwa ${fmtDuration(st.eta)}` : ''}{q.length ? ` · danach noch ${q.length}` : ''}</p>{st.route === 'recorder' && <Note level="warnung">Dieser Clip wird in Echtzeit aufgenommen. Bitte die App sichtbar lassen und nichts anderes öffnen.</Note>}<div class="row"><button onClick={cancelRender}>Abbrechen</button><span class="mute small">Bitte App offen lassen.</span></div></section>}
    {!st && miss.length > 0 && c && <section class="card"><div class="row between"><div class="grow"><h2>{miss.length === 1 ? 'Ein Clip wartet' : `${miss.length} Clips warten`}</h2><p class="mute small">{route ? `Je eine Version für TikTok und Shorts. Weg: ${routeLabel[route]}, dauert etwa ${fmtDuration(estimate('render', sec, c))}.` : 'Dieses Gerät kann keine Videos erstellen. Bitte iPadOS aktualisieren.'}</p>{route === 'recorder' && !/mp4/.test(c.recorder ?? '') && <p class="small">Achtung: Dieses Gerät nimmt nicht als MP4 auf. TikTok und YouTube nehmen das Video vielleicht nicht an.</p>}</div><button class="primary big" disabled={!route || !miss.some(m => openIds.value.has(m.video_id))} onClick={() => miss.forEach(m => enqueue(m.id, ['tiktok', 'youtube']))}>Alle erstellen</button></div></section>}
    {yes.length ? <div class="grid">{yes.map(x => <ClipCard id={x.id} key={x.id} />)}</div> : <section class="card"><h2>Noch keine Clips angenommen</h2><p>Nimm beim Prüfen einen Clip an, dann erscheint er hier.</p><a class="btn" href="#/">Zur Startseite</a></section>}
  </Page>;
}
function ClipCard({ id }: { id: string }) {
  const c = table('clips').value.find(x => x.id === id)!, rs = table('renders').value.filter(r => r.clip_id === id), [sel, setSel] = useState<Variant>('tiktok'), r = rs.find(x => x.variant === sel) ?? null, f = useShare(r), [play, setPlay] = useState(false), [more, setM] = useState(false), err = renderErrors.value[keyOf(id, sel)], busy = renderState.value?.clip === id && renderState.value.variant === sel || renderQueue.value.some(q => q.clip === id && q.variant === sel), posted = table('posted').value.filter(p => p.clip_id === id), lvl = r && qcLevel(r.qc), warn = r?.qc.filter(q => q.level !== 'gut') ?? [], old = r && r.title !== c.title;
  return <article class="card clipcard">{r ? <button style="padding:0;border-radius:0;display:block;min-height:0;background:#000" aria-label={`${c.title} ansehen`} onClick={() => setPlay(true)}><Sheet r={r} /></button> : <div class="thumb" style="display:grid;place-items:center;color:#fff">{busy ? 'Wird erstellt …' : 'Noch nicht erstellt'}</div>}
    <div class="b"><div class="tabs">{(['tiktok', 'youtube', 'meme'] as const).map(v => <button class="sm" key={v} aria-selected={sel === v} onClick={() => setSel(v)}>{VNAME[v]}{rs.some(x => x.variant === v) ? ' ✓' : ''}</button>)}</div><h3>{c.title}</h3>
      {err && <Note level="fehler">{err}</Note>}
      {r && <div class="row small"><Pill level={lvl === 'gut' || r.qc_confirmed && lvl === 'warnung' ? 'gut' : lvl!}>{lvl === 'gut' ? 'Prüfung bestanden' : r.qc_confirmed ? 'Von dir bestätigt' : `${warn.length} ${warn.length === 1 ? 'Hinweis' : 'Hinweise'}`}</Pill><span class="mute num">{fmtDuration(r.duration)} · {fmtBytes(r.bytes)}</span></div>}
      {r && warn.length > 0 && !r.qc_confirmed && <Note level={lvl!}>{warn.map(w => <div class="small" key={w.key}><b>{w.label}:</b> {w.text}</div>)}<button class="sm" style="margin-top:8px" onClick={() => patch('renders', r.id, { qc_confirmed: true })}>Gesehen, ist in Ordnung</button></Note>}
      {posted.length > 0 && <p class="small mute">Gepostet: {posted.map(p => `${p.account} (${p.platform === 'tiktok' ? 'TikTok' : 'YouTube'})`).join(', ')}</p>}
      {r ? <><button class="primary" disabled={f === undefined} onClick={act(() => shareFile(f))}>{f === undefined ? 'Wird vorbereitet …' : 'Teilen oder sichern'}</button><div class="row"><button class="sm grow" onClick={() => { const t = postText(c, sel === 'youtube' ? 'youtube' : 'tiktok', 0, table('campaigns').value.find(k => k.id === c.campaign_id)?.required_tags); void copy([t.title, t.body].filter(Boolean).join('\n\n'), 'Text kopiert'); }}>Text kopieren</button><button class="sm" onClick={() => setM(true)}>Mehr</button></div></> : <div class="row"><button class="primary grow" disabled={busy || !openIds.value.has(c.video_id)} onClick={() => enqueue(id, [sel])}>{busy ? 'Wird erstellt …' : 'Erstellen'}</button><a class="btn" href={'#/clip/' + id}>Bearbeiten</a></div>}
    </div>
    {play && r && <Watch r={r} close={() => setPlay(false)} />}
    {more && r && <Modal label="Mehr zu diesem Video" onClose={() => setM(false)}><div class="col"><h2>{VNAME[r.variant]}: {c.title}</h2>{old && <Note>Der Titel wurde seit dem Erstellen geändert.</Note>}<Sheet r={r} /><div class="list">{r.qc.map(q => <div key={q.key}><Pill level={q.level} /><span class="grow small"><b>{q.label}:</b> {q.text}</span></div>)}</div><p class="mute small">Erstellt mit: {routeLabel[r.route as 'webcodecs']}</p>
      <a class="btn" href={'#/clip/' + id}>Bearbeiten</a><button disabled={!openIds.value.has(c.video_id)} onClick={() => { enqueue(id, [r.variant]); setM(false); }}>Neu erstellen</button>{r.beats && r.beats.length > 0 && <button onClick={() => copy(r.beats!.map(b => b.toFixed(2)).join('\n'), 'Takt-Zeiten kopiert')}>Takt-Zeiten kopieren</button>}
      <button onClick={act(() => info('In Fotos sichern', 'Tippe auf „Teilen oder sichern“ und dann im Menü auf „Video sichern“. Für die Dateien-App wähle „In Dateien sichern“.'))}>Wie sichere ich in Fotos?</button><button class="danger" onClick={act(async () => { if (await ask('Video löschen?', 'Der Clip selbst bleibt erhalten und kann neu erstellt werden.', 'Löschen', { danger: true })) { setM(false); await deleteRender(r.id); } })}>Dieses Video löschen</button><button class="primary" onClick={() => setM(false)}>Schließen</button></div></Modal>}
  </article>;
}
export function Watch({ r, close }: { r: RenderRecord; close: () => void }) {
  const [u, set] = useState<string | null>(null), [no, setNo] = useState(false); useEffect(() => { let x = ''; void readFile(r.file).then(f => { if (!f) return setNo(true); x = URL.createObjectURL(f.type ? f : new Blob([f], { type: r.mime })); set(x); }); return () => { if (x) URL.revokeObjectURL(x); }; }, [r.file]);
  return <Modal label={r.title} onClose={close}><div class="col">{no ? <Note level="fehler">Das Video ist nicht mehr da. Bitte neu erstellen.</Note> : <div class={'stage phone' + (r.variant === 'meme' ? ' sq' : '')}>{u && <video src={u} controls autoplay playsInline />}</div>}<button class="primary" onClick={close}>Schließen</button></div></Modal>;
}
