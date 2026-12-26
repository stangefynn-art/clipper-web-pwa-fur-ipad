import { useState } from 'preact/hooks';
import type { VideoRecord } from '../core/types';
import { classifyLink, computerCommand, type LinkInfo } from '../core/links';
import { fmt, fmtBytes, fmtDuration, parseTime } from '../core/time';
import { settings, table, put } from '../data/db';
import { addVideo, isVideoFile, openIds, reattach, removeVideo, reopen } from '../media/source';
import { importSide } from '../data/backup';
import { act, ask, copy, Field, FileButton, go, Modal, Note, Page, toast } from './kit';
import { emptyCampaign, uid } from '../core/defaults';
import { needsInstall } from './app';

export async function takeFiles(files: File[], handles?: any[]): Promise<VideoRecord | null> {
  const vids = files.filter(isVideoFile), side = files.filter(f => !isVideoFile(f)); let first: VideoRecord | null = null; const errs: string[] = [];
  for (const [i, f] of vids.entries()) { toast(`„${f.name}“ wird gelesen …`); try { const v = await addVideo(f, handles?.[files.indexOf(f)] ?? undefined, { queue_pos: Date.now() + i }); first ??= v; } catch (e: any) { errs.push(`${f.name}: ${e.message}`); } }
  if (side.length) { if (!first) throw new Error(vids.length ? errs.join('\n') : 'Das ist kein Video. Untertitel und Chat-Dateien kannst du auf der Seite eines Videos hinzufügen.'); for (const f of side) toast(await importSide(first.id, f)); }
  if (errs.length) throw new Error(errs.join('\n')); return first;
}
export const pickVideos = async () => { // nur wo der Browser den Dateizugriff merken kann
  const h = await (window as any).showOpenFilePicker({ multiple: true, types: [{ description: 'Videos', accept: { 'video/*': ['.mp4', '.mov', '.mkv', '.webm', '.m4v', '.ts'] } }] }); return takeFiles(await Promise.all(h.map((x: any) => x.getFile())), h);
};
const next = (v: VideoRecord | null) => { if (v) go('/video/' + v.id); };
export function DropZone({ children, onFiles }: { children: any; onFiles: (f: File[]) => void }) {
  const [over, set] = useState(false);
  return <div class={'drop' + (over ? ' over' : '')} onDragOver={e => { e.preventDefault(); set(true); }} onDragLeave={() => set(false)} onDrop={e => { e.preventDefault(); set(false); const f = [...(e.dataTransfer?.files ?? [])]; if (f.length) onFiles(f); }}>{children}</div>;
}
export function Home() {
  const vids = [...table('videos').value].sort((a, b) => b.queue_pos - a.queue_pos), clips = table('clips').value, renders = table('renders').value, v = vids[0], cl = v ? clips.filter(c => c.video_id === v.id) : [], open = cl.filter(c => c.status === 'neu').length, yes = clips.filter(c => c.status === 'ja').length;
  const [link, setLink] = useState(() => { const p = new URLSearchParams(location.search), l = p.get('link') || p.get('text') || ''; return l; }), step = !v ? 1 : !cl.length ? 2 : open ? 3 : yes || renders.length ? 4 : 2;
  const last = settings.value.last_backup, needBackup = clips.length > 0 && (!last || Date.now() - +new Date(last) > 7 * 864e5);
  return <Page title="Clipper" back={null} right={<a class="btn sm" href="#/mehr">Mehr Optionen</a>}>
    {needsInstall() && <Note><b>Als App installieren:</b> In Safari auf Teilen tippen, dann „Zum Home-Bildschirm“. Danach die App von dort öffnen.</Note>}
    <nav class="steps" aria-label="Ablauf">
      <FileButton class={'step' + (step === 1 ? ' next' : '')} accept="video/*,.mkv,.ts,.srt,.json" multiple onFiles={f => act(async () => next(await takeFiles(f)))()}><b>1</b>Video wählen<span>Aus Dateien oder Fotos</span></FileButton>
      <button class={'step' + (step === 2 ? ' next' : '')} disabled={!v} onClick={() => go((v!.analysis_done ? '/suche/' : '/video/') + v!.id)}><b>2</b>Beste Clips finden<span>{v ? v.name : 'Zuerst ein Video wählen'}</span></button>
      <button class={'step' + (step === 3 ? ' next' : '')} disabled={!cl.some(c => c.status !== 'aussortiert')} onClick={() => go('/pruefen/' + v!.id)}><b>3</b>Prüfen<span>{open ? `${open} ${open === 1 ? 'Clip wartet' : 'Clips warten'}` : 'Mit dem Finger wischen'}</span></button>
      <button class={'step' + (step === 4 ? ' next' : '')} disabled={!yes && !renders.length} onClick={() => go('/fertig')}><b>4</b>Fertig und Teilen<span>{renders.length ? `${renders.length} fertige Videos` : yes ? `${yes} angenommen` : 'Noch nichts angenommen'}</span></button>
    </nav>
    {needBackup && <Note level="warnung"><div class="row between"><span class="grow">Safari kann Daten löschen, wenn der Speicher knapp wird. Bitte einmal pro Woche sichern.</span><a class="btn sm" href="#/mehr/sicherung">Jetzt sichern</a></div></Note>}
    <DropZone onFiles={f => act(async () => next(await takeFiles(f)))()}><p class="mute">Du kannst Videos auch aus einer anderen App hierher ziehen.</p><div class="row" style="justify-content:center"><FileButton accept="video/*,.mkv,.ts" multiple onFiles={f => act(async () => next(await takeFiles(f)))()}>Videos auswählen</FileButton>{'showOpenFilePicker' in window && <button onClick={act(async () => next(await pickVideos()))}>Auswählen und merken</button>}</div></DropZone>
    <LinkBox value={link} set={setLink} />
    {vids.length > 0 && <section class="card"><h2>Meine Videos</h2><div class="list">{vids.map(x => <VideoRow v={x} key={x.id} />)}</div></section>}
  </Page>;
}
function VideoRow({ v }: { v: VideoRecord }) {
  const n = table('clips').value.filter(c => c.video_id === v.id && c.status !== 'aussortiert').length, isOpen = openIds.value.has(v.id);
  return <div><a class="grow col" style="gap:0;color:inherit;text-decoration:none" href={'#/video/' + v.id}><b class="trunc">{v.name}</b><span class="mute small">{fmtDuration(v.duration)} · {n ? `${n} Clips` : v.analysis_done ? 'Text fertig' : v.analyzed_to != null ? `Text bis ${fmt(v.analyzed_to)}` : 'noch nicht untersucht'}{isOpen ? '' : ' · Datei neu wählen'}</span></a><button class="ghost danger sm" aria-label={`${v.name} aus der Liste entfernen`} onClick={act(async () => { if (await ask('Video entfernen?', 'Text und Vorschläge zu diesem Video werden gelöscht. Fertige Clips und dein Original bleiben erhalten.', 'Entfernen', { danger: true })) await removeVideo(v.id); })}>Entfernen</button></div>;
}
/** iOS vergisst Dateien nach dem Schließen. Hier wird dieselbe Datei wieder verbunden. */
export function Reattach({ v }: { v: VideoRecord }) {
  if (openIds.value.has(v.id)) return null;
  return <Note level="warnung"><div class="row between"><span class="grow"><b>Bitte „{v.name}“ noch einmal auswählen.</b><br /><span class="small">Das iPad vergisst den Zugriff, wenn die App geschlossen wird. Dein Fortschritt ist gespeichert.</span></span><FileButton class="primary" accept="video/*,.mkv,.ts" onFiles={f => act(() => reattach(v, f[0]!))()}>Datei auswählen</FileButton>{'showOpenFilePicker' in window && <button onClick={act(() => reopen(v.id, true))}>Zugriff erlauben</button>}</div></Note>;
}
function LinkBox({ value, set }: { value: string; set: (v: string) => void }) {
  const [res, setRes] = useState<LinkInfo | null>(null), [fail, setFail] = useState(false), [p, setP] = useState<number | null>(null);
  const check = act(async () => {
    const l = classifyLink(value); setFail(false); if (l.kind === 'ungueltig') throw new Error('Das ist kein vollständiger Link. Er beginnt mit https://'); if (l.kind !== 'datei') { setRes(l); return; }
    try {
      setP(0); const r = await fetch(l.direct!, { credentials: 'omit' }), type = r.headers.get('content-type') ?? ''; if (!r.ok || /text\/html/.test(type) || !r.body) throw new Error('kein Video');
      const total = Number(r.headers.get('content-length')) || 0; if (total > 1.5e9) throw new Error('zu groß'); const parts: Blob[] = []; let buf: BlobPart[] = [], n = 0, got = 0; const rd = r.body.getReader(); for (;;) { const { done, value: c } = await rd.read(); if (done) break; buf.push(c as any); n += c.length; got += c.length; if (n > 32e6) { parts.push(new Blob(buf)); buf = []; n = 0; } setP(total ? got / total : 0.5); } parts.push(new Blob(buf));
      const name = decodeURIComponent(new URL(l.url).pathname.split('/').pop() || 'video.mp4'), f = new File(parts, /\.\w{2,4}$/.test(name) ? name : name + '.mp4', { type: type || 'video/mp4' }), v = await addVideo(f, undefined, { source_url: l.url }); toast('Video geladen. Es bleibt nur bis zum Schließen der App verbunden.'); next(v);
    } catch (e) { console.warn(e); setRes(l); setFail(true); } finally { setP(null); }
  });
  return <details class="card" open={!!value || undefined}><summary>Ich habe einen Link</summary><div class="row nowrap"><input type="url" aria-label="Link" placeholder="https://…" value={value} onInput={e => set(e.currentTarget.value)} /><button class="primary" disabled={!value || p != null} onClick={check}>{p != null ? `${Math.round(p * 100)} %` : 'Prüfen'}</button></div>
    {res && fail && <Note level="warnung"><b>Dieser Link lässt sich hier nicht direkt laden.</b><p>So geht es:</p><ol style="margin:0;padding-left:1.3em"><li><a href={res.url} target="_blank" rel="noopener noreferrer">Link öffnen</a></li><li>Auf „Laden“ oder „Herunterladen“ tippen und in Dateien speichern.</li><li>Hierher zurückkommen und oben bei Schritt 1 die Datei auswählen.</li></ol></Note>}
    {res && !fail && res.kind !== 'datei' && <PlatformLink l={res} close={() => setRes(null)} />}</details>;
}
function PlatformLink({ l, close }: { l: LinkInfo; close: () => void }) {
  const [a, sa] = useState(''), [b, sb] = useState(''), [camp, sc] = useState(''), cs = table('campaigns').value, cmd = computerCommand(l, parseTime(a), parseTime(b)), yt = l.kind === 'youtube';
  return <Modal label="Link" onClose={close}><div class="col" style="gap:16px"><h2>{yt ? 'YouTube' : 'Twitch'}-Link erkannt</h2><p>Die App kann Videos von {yt ? 'YouTube' : 'Twitch'} nicht selbst laden, weil der Browser das sperrt. Auf einem Computer geht es mit dem Befehl unten. Benutze ihn nur für Material, das du verwenden darfst{yt ? '; YouTube erlaubt das Herunterladen nur mit Erlaubnis' : ''}.</p>
    {l.kind !== 'twitch_clip' && <div class="fields"><Field label="Von" hint="z. B. 1:05:00" value={a} set={sa} /><Field label="Bis" value={b} set={sb} /></div>}
    <pre class="note pre small" style="margin:0">{cmd}</pre><button class="primary" onClick={() => copy(cmd, 'Befehl kopiert')}>Befehl kopieren</button>
    <label class="f">Link in einer Kampagne speichern<select value={camp} onChange={e => sc(e.currentTarget.value)}><option value="">Bitte wählen</option>{cs.map(c => <option value={c.id} key={c.id}>{c.name}</option>)}<option value="neu">Neue Kampagne</option></select></label>
    <div class="row" style="justify-content:flex-end"><button onClick={close}>Schließen</button><button disabled={!camp} onClick={act(async () => { const span = parseTime(a) != null && parseTime(b) != null ? ` (${a}–${b})` : '', c = camp === 'neu' ? { ...emptyCampaign(uid('k')), name: 'Neue Kampagne' } : cs.find(x => x.id === camp)!; await put('campaigns', { ...c, source_links: [...new Set([...c.source_links, l.url + span])] }); toast('Link gespeichert'); close(); })}>Link speichern</button></div></div></Modal>;
}
