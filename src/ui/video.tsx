import { useEffect, useRef, useState } from 'preact/hooks';
import type { VideoRecord } from '../core/types';
import { fmt, fmtBytes, fmtDuration, clamp } from '../core/time';
import { get, patch, table } from '../data/db';
import { importSide, videoZip } from '../data/backup';
import { saveFile } from '../data/files';
import { analysisError, analyze, cancelAnalysis, modelCached, progress } from '../media/analyze';
import { caps, estimate, whisperPlan } from '../media/capabilities';
import { fileOf, openIds, reopen, urlOf } from '../media/source';
import { describeTranscript } from '../core/formats';
import { act, ask, Bar, drag, Field, FileButton, go, Note, Page, toast, useAsync } from './kit';
import { Reattach } from './home';

export const LANGS: [string, string][] = [['german', 'Deutsch'], ['english', 'Englisch'], ['auto', 'Automatisch'], ['turkish', 'Türkisch'], ['arabic', 'Arabisch'], ['russian', 'Russisch'], ['polish', 'Polnisch'], ['french', 'Französisch'], ['spanish', 'Spanisch'], ['italian', 'Italienisch'], ['portuguese', 'Portugiesisch'], ['dutch', 'Niederländisch'], ['japanese', 'Japanisch']];
/** Bereich auf einer Leiste wählen: zwei Griffe, je mit Pfeiltasten bedienbar. */
export function Range({ dur, a, b, set, live, height = 72 }: { dur: number; a: number; b: number; set: (a: number, b: number) => void; live?: (t: number) => void; height?: number }) {
  const r = useRef<HTMLDivElement>(null), [v, sv] = useState<[number, number]>([a, b]); useEffect(() => sv([a, b]), [a, b]);
  const grab = (i: 0 | 1) => (e: PointerEvent) => { const w = r.current!.clientWidth, s = v[i]; let n = v; drag(e, dx => { const t = clamp(s + dx / w * dur, i ? n[0] + 1 : 0, i ? dur : n[1] - 1); n = i ? [n[0], t] : [t, n[1]]; sv(n); live?.(t); }, () => set(...n)); };
  const key = (i: 0 | 1) => (e: KeyboardEvent) => { const d = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0; if (!d) return; e.preventDefault(); const t = clamp(v[i] + d * (e.shiftKey ? 60 : 5), i ? v[0] + 1 : 0, i ? dur : v[1] - 1); set(i ? v[0] : t, i ? t : v[1]); live?.(t); };
  return <div class="tl" ref={r} style={{ height }}><div style={{ position: 'absolute', top: 0, bottom: 0, left: `${v[0] / dur * 100}%`, right: `${100 - v[1] / dur * 100}%`, background: 'color-mix(in srgb,var(--acc) 22%,transparent)' }} />{([0, 1] as const).map(i => <div key={i} class="h" role="slider" tabIndex={0} aria-label={i ? 'Ende' : 'Start'} aria-valuemin={0} aria-valuemax={Math.round(dur)} aria-valuenow={Math.round(v[i])} aria-valuetext={fmt(v[i])} style={{ left: `clamp(24px,${v[i] / dur * 100}%,calc(100% - 24px))` }} onPointerDown={grab(i)} onKeyDown={key(i)} />)}</div>;
}
export function VideoPage({ id }: { id: string }) {
  const v = table('videos').value.find(x => x.id === id), p = progress.value?.video === id ? progress.value : null, other = progress.value && progress.value.video !== id, vid = useRef<HTMLVideoElement>(null), c = caps.value, [playErr, setPE] = useState(false);
  useEffect(() => { void reopen(id); }, [id]); const t = useAsync(async () => v?.analyzed_to != null || v?.analysis_done ? get('transcripts', id) : undefined, [id, v?.analysis_done, p == null]); if (!v) return <Page title="Video"><p>Dieses Video ist nicht mehr in der Liste.</p></Page>;
  const url = openIds.value.has(id) ? urlOf(id) : null, span = v.range[1] - v.range[0], left = v.range[1] - Math.max(v.range[0], v.analyzed_to ?? v.range[0]), plan = c && whisperPlan(c), started = v.analyzed_to != null && !v.analysis_done, imported = t?.model === 'srt-import' || t?.model === 'import';
  const change = (a: number, b: number) => act(async () => { a = Math.round(a); b = b >= v.duration - 1 ? v.duration : Math.round(b); if (a === v.range[0] && b === v.range[1]) return; if (a !== v.range[0] && v.analyzed_to != null && !imported && !(await ask('Bereich ändern?', 'Wenn der Start sich ändert, wird der Text neu erstellt.', 'Ändern'))) return; await patch('videos', id, { range: [a, b], ...(a !== v.range[0] ? { analyzed_to: null, analysis_done: imported } : v.analyzed_to != null ? { analysis_done: imported || v.analyzed_to >= b - 0.1 } : {}) }); })();
  const start = act(async () => {
    if (!plan) return; const f = fileOf(id) ?? await reopen(id, true); if (!f) throw new Error('Bitte das Video zuerst wieder auswählen.');
    if (!imported && !(await modelCached(plan))) { if (!navigator.onLine) throw new Error('Das Sprachmodell fehlt noch und das iPad ist offline. Bitte einmal mit dem Internet verbinden.'); if (!(await ask('Sprachmodell laden?', `Damit das iPad Sprache versteht, lädt die App einmalig etwa ${plan.mb} MB. Danach geht es auch ohne Internet.\n\nAm besten im WLAN.`, `${plan.mb} MB laden`))) return; }
    await analyze(table('videos').value.find(x => x.id === id)!); toast('Fertig! Jetzt die besten Clips finden.'); if (location.hash.endsWith('/video/' + id)) go('/suche/' + id);
  });
  return <Page title={v.name}>
    <Reattach v={v} />
    <div class="two"><div class="col">
      {url && !playErr ? <div class="stage"><video ref={vid} src={url} controls playsInline preload="metadata" style="max-height:52dvh" onError={() => setPE(true)} /></div> : playErr ? <Note level="warnung">Der Browser kann dieses Format nicht abspielen. Das Untersuchen kann trotzdem klappen, die Vorschau aber nicht. Am besten als MP4 (H.264) speichern.</Note> : null}
      <p class="mute small">{fmtDuration(v.duration)} · {fmtBytes(v.size)}{v.width ? ` · ${v.width}×${v.height}` : ''}</p>
    </div><div class="col" style="gap:16px">
      {p ? <section class="card" aria-live="off"><h2>{p.text}</h2>{p.stage === 'modell' && p.mb ? <><Bar p={p.mb[0] / p.mb[1]} /><p class="num mute">{fmtBytes(p.mb[0])} von {fmtBytes(p.mb[1])}</p></> : <><Bar p={p.done / p.total} /><p class="num">{fmt(p.done)} von {fmt(p.total)}{p.eta != null && <span class="mute"> · noch etwa {fmtDuration(p.eta)}</span>}</p></>}<Note level="warnung"><b>Bitte App offen lassen.</b> Der Bildschirm bleibt an. Am besten ans Ladekabel anschließen.</Note><button onClick={cancelAnalysis}>Anhalten</button></section>
      : <section class="card"><h2>{v.analysis_done ? 'Text ist fertig' : started ? 'Weitermachen' : 'Sprache zu Text'}</h2>
        {analysisError.value?.video === id && <Note level="fehler">{analysisError.value.text}</Note>}
        {t && (v.analysis_done || started) && <p class="mute small">{describeTranscript(t)}{started && ` · bis ${fmt(v.analyzed_to!)}`}</p>}
        {v.analysis_done ? <button class="primary big" onClick={() => go('/suche/' + id)}>Beste Clips finden</button> : <><button class="primary big" disabled={!plan || !openIds.value.has(id) || !!other} onClick={start}>{started ? 'Weitermachen' : 'Untersuchen starten'}</button><p class="mute small">{other ? 'Ein anderes Video wird gerade untersucht.' : plan && c ? `Dauert auf diesem Gerät ungefähr ${fmtDuration(estimate('analyse', left, c))} (${plan.model.label}es Sprachmodell).` : 'Gerät wird geprüft …'}</p></>}
        {imported && !v.analyzed_to && openIds.value.has(id) && <button onClick={start}>Lautstärke und Lacher zusätzlich messen</button>}
      </section>}
      <section class="card"><h2>Welcher Abschnitt?</h2><Range dur={v.duration} a={v.range[0]} b={v.range[1]} set={change} live={x => { if (vid.current) vid.current.currentTime = x; }} /><div class="row between num"><b>{fmt(v.range[0])}</b><span class="mute">{fmtDuration(span)}</span><b>{fmt(v.range[1])}</b></div><div class="row"><button class="sm" disabled={!vid.current && !url} onClick={() => vid.current && change(Math.min(vid.current.currentTime, v.range[1] - 1), v.range[1])}>Start = aktuelles Bild</button><button class="sm" disabled={!url} onClick={() => vid.current && change(v.range[0], Math.max(vid.current.currentTime, v.range[0] + 1))}>Ende = aktuelles Bild</button></div></section>
    </div></div>
    <details class="card"><summary>Mehr Optionen</summary><div class="fields">
      <Field label="Sprache im Video" value={v.language} options={LANGS} set={x => patch('videos', id, { language: x })} />
      <Field label="Streamer" hint="für gemerkte Bildausschnitte" value={v.streamer} set={x => patch('videos', id, { streamer: x.trim() })} />
      <Field label="Kampagne" value={v.campaign_id ?? ''} options={[['', 'Keine'], ...table('campaigns').value.map(k => [k.id, k.name] as [string, string])]} set={x => patch('videos', id, { campaign_id: x || null })} />
      {v.audio_tracks > 1 && <Field label="Tonspur zum Anhören" value={v.audio_track} options={Array.from({ length: v.audio_tracks }, (_, i) => [String(i), `Spur ${i + 1}`])} set={x => patch('videos', id, { audio_track: +x })} />}
      {v.audio_tracks > 1 && <Field label="Mikrofon-Spur" hint="dann wird Spielton leiser" value={v.mic_track ?? ''} options={[['', 'Nicht getrennt'], ...Array.from({ length: v.audio_tracks }, (_, i) => [String(i), `Spur ${i + 1}`] as [string, string])]} set={x => patch('videos', id, { mic_track: x === '' ? null : +x })} />}
    </div><div class="row"><FileButton accept=".srt,.vtt,.json,.zip,application/json,text/plain" onFiles={f => act(async () => { for (const x of f) toast(await importSide(id, x)); })()}>Untertitel, Chat oder Daten hinzufügen</FileButton><button onClick={act(async () => { const z = await videoZip(id); await saveFile(z.blob, z.name, 'application/zip'); })}>Daten dieses Videos sichern</button>{(v.analyzed_to != null || t) && !p && <button class="danger" onClick={act(async () => { if (await ask('Neu anfangen?', 'Der Text wird verworfen und neu erstellt.', 'Neu anfangen', { danger: true })) { const { del } = await import('../data/db'); await del('transcripts', id); await del('signals', id); await del('brain', id); await patch('videos', id, { analyzed_to: null, analysis_done: false }); } })}>Text neu erstellen</button>}</div></details>
  </Page>;
}
