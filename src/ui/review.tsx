import { useEffect, useRef, useState } from 'preact/hooks';
import type { Clip, ClipStatus } from '../core/types';
import { uid } from '../core/defaults';
import { clipParts } from '../core/edl';
import { fmt, fmtDuration } from '../core/time';
import { put, patch, table, del } from '../data/db';
import { act, drag, go, Modal, Note, Page, toast, useKeys } from './kit';
import { Reattach } from './home';
import { usePlayer } from './player';

/** Daumen hoch/runter mit Notiz: fließt als Beispiel in die nächste Clip-Suche ein. */
export async function rate(c: Clip, thumb: 'up' | 'down' | undefined, note = c.note ?? ''): Promise<void> {
  await patch('clips', c.id, { thumb, note }); const id = 'fb_' + c.id; if (!thumb) await del('examples', id); else await put('examples', { id, good: thumb === 'up', text: `${c.title}: ${c.hook} … ${c.punchline}`, note, clip_id: c.id });
}
export function Thumbs({ c }: { c: Clip }) {
  const [open, set] = useState(false), [n, sn] = useState(c.note ?? '');
  return <div class="col"><div class="row"><span class="grow small mute">Lernen für die nächste Suche</span>{(['up', 'down'] as const).map(t => <button key={t} class={'icon' + (c.thumb === t ? ' primary' : '')} aria-pressed={c.thumb === t} aria-label={t === 'up' ? 'Daumen hoch' : 'Daumen runter'} onClick={act(async () => { const v = c.thumb === t ? undefined : t; await rate(c, v); set(!!v); })}>{t === 'up' ? '👍' : '👎'}</button>)}</div>{open && <input type="text" aria-label="Kurze Notiz" placeholder="Warum? (kurz)" value={n} onInput={e => sn(e.currentTarget.value)} onBlur={e => rate(c, c.thumb, e.currentTarget.value)} />}</div>;
}
export function ReviewPage({ id }: { id?: string }) {
  const all = table('clips').value.filter(c => (!id || c.video_id === id) && c.status !== 'aussortiert').sort((a, b) => b.score - a.score), out = table('clips').value.filter(c => (!id || c.video_id === id) && c.status === 'aussortiert').sort((a, b) => b.score - a.score), [undo, setU] = useState<{ id: string; was: ClipStatus }[]>([]), v = table('videos').value.find(x => x.id === (id ?? all[0]?.video_id));
  const open = [...all.filter(c => c.status === 'neu')], cur = open[0], done = all.length - open.length, yes = all.filter(c => c.status === 'ja').length, maybe = all.filter(c => c.status === 'vielleicht');
  const decide = async (c: Clip, s: ClipStatus) => { setU([...undo, { id: c.id, was: c.status }]); await patch('clips', c.id, { status: s }); }, back = async () => { const u = undo.at(-1); if (!u) return; setU(undo.slice(0, -1)); await patch('clips', u.id, { status: u.was }); };
  return <Page title={cur ? `Prüfen (${done + 1} von ${all.length})` : 'Prüfen'} back={id ? '/' : '/fertig'} right={undo.length ? <button class="sm" onClick={act(back)}>Rückgängig</button> : undefined}>
    {v && <Reattach v={v} />}
    {cur ? <Card key={cur.id} c={cur} decide={s => act(() => decide(cur, s))()} /> : <section class="card" style="align-items:center;text-align:center;padding:32px 16px"><h2>{all.length ? 'Alles geprüft' : 'Hier gibt es noch keine Clips'}</h2>{all.length > 0 && <><p>{yes} angenommen{maybe.length ? `, ${maybe.length} vielleicht` : ''}, {all.length - yes - maybe.length} abgelehnt.</p><div class="row" style="justify-content:center">{yes > 0 && <button class="primary big" onClick={() => go('/fertig')}>Videos erstellen</button>}{maybe.length > 0 && <button onClick={act(() => put('clips', ...maybe.map(c => ({ ...c, status: 'neu' as const }))))}>„Vielleicht“ noch einmal ansehen</button>}</div></>}{!all.length && id && <a class="btn" href={'#/suche/' + id}>Clips suchen</a>}</section>}
    <details class="card"><summary>Mehr Optionen</summary><div class="col">
      {id && v && <button onClick={act(async () => { const s = Math.min(v.duration - 20, v.range[0]), c = manual(id, s, Math.min(v.duration, s + 30)); await put('clips', c); go('/clip/' + c.id); })}>Eigenen Clip von Hand anlegen</button>}
      {all.filter(c => c.status !== 'neu').length > 0 && <><h3>Geprüfte</h3><div class="list">{all.filter(c => c.status !== 'neu').map(c => <Row c={c} key={c.id} extra={{ ja: 'Angenommen', nein: 'Abgelehnt', vielleicht: 'Vielleicht' }[c.status as 'ja']} />)}</div></>}
      {out.length > 0 && <><h3>Aussortierte ({out.length})</h3><p class="mute small">Diese Vorschläge hat die App nicht genommen. Du kannst sie zurückholen.</p><div class="list">{out.map(c => <Row c={c} key={c.id} extra={c.rejected_reason} restore />)}</div></>}
      {!all.length && !out.length && <p class="mute">Noch nichts da.</p>}
    </div></details>
  </Page>;
}
export function manual(videoId: string, s: number, e: number): Clip {
  const id = uid('c'); return { id, start: s, end: e, category: 'eigener', hook: '', punchline: '', punchline_t: (s + e) / 2, standalone: true, standalone_reason: '', scores: { hook: 0, punchline: 0, clarity: 0, emotion: 0, shareability: 0 }, score: 0, reason: 'Von Hand angelegt', titles: [], hashtags: [], risks: [], video_id: videoId, status: 'ja', parts: null, title: 'Mein Clip', description: '', tags: [], caption_words: null, captions_on: true, template: null, campaign_id: table('videos').value.find(v => v.id === videoId)?.campaign_id ?? null, effects: { hook_text: false, hook_text_value: '', trim_pauses: false, teaser: null, voice: { on: false, preset: 'chipmunk', points: [] }, zooms: { on: false, at: [] }, freeze: { on: false }, meme_text: '', layout_switches: [{ t: 0, layout: 'A' }], sfx: [], music_id: null, music_db: -20, beat_zooms: false }, created_at: new Date().toISOString() };
}
const Row = ({ c, extra, restore }: { c: Clip; extra?: string; restore?: boolean }) => <div><a class="grow" style="color:inherit;text-decoration:none" href={'#/clip/' + c.id}><b>{c.title}</b><br /><span class="mute small"><span class="num">{fmt(c.start)}</span>{c.score ? ` · Note ${String(c.score).replace('.', ',')}` : ''}{extra ? ` · ${extra}` : ''}</span></a>{restore ? <button class="sm" onClick={act(async () => { await patch('clips', c.id, { status: 'neu' }); toast('Zurückgeholt'); })}>Zurückholen</button> : <button class="sm" onClick={act(() => patch('clips', c.id, { status: 'neu' }))}>Neu prüfen</button>}</div>;

function Card({ c, decide }: { c: Clip; decide: (s: ClipStatus) => void }) {
  const p = usePlayer(c.video_id, clipParts(c)), el = useRef<HTMLDivElement>(null), [d, setD] = useState<[number, number]>([0, 0]), [gone, setG] = useState(false), moved = useRef(false), [why, setW] = useState(false), dur = clipParts(c).reduce((a, x) => a + x.e - x.s, 0), first = clipParts(c)[0]!.s;
  const leave = (s: ClipStatus, x: number, y: number) => { if (gone) return; setG(true); setD([x, y]); p.ref.current?.pause(); setTimeout(() => decide(s), matchMedia('(prefers-reduced-motion:reduce)').matches ? 0 : 190); };
  const yes = () => leave('ja', innerWidth, 0), no = () => leave('nein', -innerWidth, 0), may = () => leave('vielleicht', 0, -innerHeight), edit = () => go('/clip/' + c.id);
  useKeys(e => { switch (e.key.toLowerCase()) { case 'a': case 'arrowright': yes(); return true; case 'r': case 'arrowleft': no(); return true; case 'v': case 'arrowup': may(); return true; case ' ': p.play(); return true; case 'e': edit(); return true; } });
  const down = (e: PointerEvent) => { if ((e.target as HTMLElement).closest('button:not(.pb),a,input,.info')) return; moved.current = false; drag(e, (x, y) => { if (Math.hypot(x, y) > 8) moved.current = true; if (moved.current) setD([x, Math.min(0, y)]); }, (x, y) => { if (!moved.current) { p.play(); return; } if (x > 110) yes(); else if (x < -110) no(); else if (y < -110) may(); else setD([0, 0]); }); };
  const [x, y] = d, st = Math.min(1, Math.abs(x) / 110), up = Math.min(1, -y / 110); useEffect(() => { el.current?.focus({ preventScroll: true }); }, []);
  return <><div class="deck"><div class="swipe" ref={el} tabIndex={-1} aria-label={`Clip: ${c.title}`} role="group" onPointerDown={down} style={{ transform: `translate(${x}px,${y}px) rotate(${x / 30}deg)`, transition: gone || (!x && !y) ? 'transform .2s ease-out' : 'none', outline: 'none' }}>
    <span class="stamp" style={{ left: 18, color: 'var(--ok)', opacity: x > 0 && x > -y ? st : 0 }}>Nehmen</span><span class="stamp" style={{ right: 18, color: 'var(--bad)', opacity: x < 0 && -x > -y ? st : 0 }}>Weg</span><span class="stamp" style={{ left: '40%', color: 'var(--warn)', opacity: -y > Math.abs(x) ? up : 0 }}>Vielleicht</span>
    <div class="stage">{p.url ? <video ref={p.ref} src={p.url} playsInline preload="auto" style="pointer-events:none" /> : <p style="color:#fff;padding:20px;text-align:center;width:100%">Vorschau erscheint, sobald du das Video wieder auswählst.</p>}{p.url && !p.playing && <button class="big pb" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:#000a;color:#fff;border-radius:99px;min-width:76px;min-height:76px;font-size:1.7rem" aria-label="Abspielen" onClick={e => { if (!e.detail) p.play(); /* Tippen übernimmt die Karte, hier nur Tastatur und VoiceOver */ }}>▶</button>}</div>
    <div class="info"><h2 style="font-size:1.4rem">{c.title}</h2><p>{c.reason}</p>{c.risks.length > 0 && <Note level="fehler"><b>Bitte prüfen:</b> {c.risks.join('; ')}</Note>}
      <div class="row small"><span class="pill num">{fmtDuration(dur)}</span>{c.score > 0 && <span class="pill">Note {String(c.score).replace('.', ',')}</span>}<span class="mute num">ab {fmt(first)}</span></div>
      <button class="ghost" style="align-self:flex-start;padding-left:0" onClick={() => setW(true)}>Alle Angaben</button><Thumbs c={c} /></div>
  </div></div>
  <div class="actions"><button onClick={no} disabled={gone}><b aria-hidden="true">❌</b>Weg</button><button onClick={may} disabled={gone}><b aria-hidden="true">🤔</b>Vielleicht</button><button onClick={edit}><b aria-hidden="true">✂️</b>Anpassen</button><button onClick={yes} disabled={gone}><b aria-hidden="true">✅</b>Nehmen</button></div>
  {why && <Modal label="Angaben zum Clip" onClose={() => setW(false)}><div class="col"><h2>{c.title}</h2><p><b>Anfang:</b> {c.hook}</p><p><b>Höhepunkt</b> bei {fmt(c.punchline_t)}: {c.punchline}</p><p><b>Ohne Vorwissen verständlich:</b> {c.standalone ? 'Ja' : 'Nein'}. {c.standalone_reason}</p><div class="list">{([['hook', 'Einstieg'], ['punchline', 'Höhepunkt'], ['clarity', 'Verständlich'], ['emotion', 'Gefühl'], ['shareability', 'Teilbar']] as const).map(([k, l]) => <div key={k} style="min-height:40px"><span class="grow">{l}</span><b class="num">{c.scores[k]}</b></div>)}</div><button class="primary" onClick={() => setW(false)}>Schließen</button></div></Modal>}</>;
}
