import { useEffect, useState } from 'preact/hooks';
import { applyFinale, autoState, blockPrompt, cancelAuto, ensureJob, finale, finalePrompt, runAuto, skipBlock, submitBlock, type Finale } from '../brain/brain';
import { settings, table, type BrainJob } from '../data/db';
import { fmt } from '../core/time';
import { act, Bar, copy, fail, go, info, Note, Page, toast, useAsync } from './kit';

/** Eine Runde der Claude-Brücke: kopieren → Claude → einfügen. */
export function Bridge({ prompt, onAnswer, label, skip }: { prompt: string | undefined; onAnswer: (raw: string) => Promise<void>; label: string; skip?: () => void }) {
  const [copied, setC] = useState(false), [manual, setM] = useState(false), [txt, setT] = useState(''), [err, setE] = useState<string | null>(null), [busy, setB] = useState(false); useEffect(() => { setC(false); setE(null); setT(''); }, [prompt]);
  const take = async (raw: string) => { setB(true); setE(null); try { if (prompt && raw.trim() === prompt.trim()) throw new Error('Das ist noch die Anfrage, nicht die Antwort. Bitte in Claude unter der Antwort auf „Kopieren“ tippen.'); await onAnswer(raw); setM(false); } catch (e: any) { setE(e.message); } finally { setB(false); } };
  const paste = async () => { let raw = ''; try { raw = await navigator.clipboard.readText(); } catch { setM(true); setE('Das iPad hat das Einfügen nicht erlaubt. Bitte unten in das Feld tippen und dort einfügen.'); return; } await take(raw); };
  return <section class="card"><h2>{label}</h2>
    <ol class="col" style="margin:0;padding-left:1.4em;gap:16px">
      <li><div class="col"><span>Anfrage kopieren</span><button class={'big ' + (copied ? '' : 'primary')} disabled={!prompt} onClick={async () => { if (prompt && await copy(prompt, 'Anfrage kopiert')) setC(true); }}>{copied ? '✓ Kopiert' : 'Kopieren'}</button></div></li>
      <li><div class="col"><span>In Claude einen <b>neuen Chat</b> öffnen, einfügen und abschicken. Danach die Antwort kopieren.</span><a class="btn" href="https://claude.ai/new" target="_blank" rel="noopener noreferrer">Claude öffnen</a></div></li>
      <li><div class="col"><span>Hierher zurückkommen</span><button class={'big ' + (copied ? 'primary' : '')} disabled={busy} onClick={paste}>{busy ? 'Wird geprüft …' : 'Antwort einfügen'}</button></div></li>
    </ol>
    {err && <Note level="fehler">{err}{/JSON/.test(err) && <div style="margin-top:10px"><button class="sm" onClick={() => copy('Bitte antworte noch einmal, und zwar nur mit dem gültigen JSON-Block, ohne Text davor oder danach.', 'Bitte an Claude kopiert')}>Bitte an Claude kopieren</button></div>}</Note>}
    {manual ? <><textarea aria-label="Antwort von Claude" placeholder="Antwort hier einfügen" value={txt} onInput={e => setT(e.currentTarget.value)} /><button class="primary" disabled={!txt.trim() || busy} onClick={() => take(txt)}>Antwort übernehmen</button></> : <div class="row between"><button class="ghost sm" onClick={() => setM(true)}>Von Hand einfügen</button>{skip && <button class="ghost sm" onClick={skip}>Block überspringen</button>}</div>}
  </section>;
}
export function SearchPage({ id }: { id: string }) {
  const v = table('videos').value.find(x => x.id === id), [job, setJ] = useState<BrainJob | null>(null), [err, setE] = useState<string | null>(null), [cur, setCur] = useState<number | null>(null), [fin, setF] = useState<Finale | null>(null), s = settings.value, auto = s.brain !== 'bruecke', a = autoState.value;
  useEffect(() => { if (v) ensureJob(v).then(j => { setJ(j); setCur(j.blocks.findIndex(b => !b.answer)); }, e => setE(e.message)); }, [id, s.brain, a == null]); const all = !!job && job.blocks.every(b => b.answer);
  useEffect(() => { if (v && job && all && !auto) finale(v, job).then(setF, fail); else setF(null); }, [job, all]);
  const prompt = useAsync(async () => v && job && cur != null && cur >= 0 && !auto ? blockPrompt(v, job, cur) : undefined, [job?.hash, cur, auto]), fprompt = useAsync(async () => v && fin && fin.finalists.length ? finalePrompt(v, fin) : undefined, [fin]);
  if (!v) return <Page title="Clips finden"><p>Dieses Video ist nicht mehr in der Liste.</p></Page>;
  const finish = async (raw: string | null) => { const r = await applyFinale(v, job!, fin!, raw); if (r.best) { toast(r.best === 1 ? 'Ein starker Clip gefunden' : `${r.best} starke Clips gefunden`); go('/pruefen/' + id); } else await info('Kein Clip war stark genug', `Alle ${r.rejected} Vorschläge lagen unter deiner Mindestnote ${s.min_score}. Du findest sie mit Begründung beim Prüfen unter „Aussortierte“. In den Einstellungen kannst du die Mindestnote senken.`).then(() => go('/pruefen/' + id)); }, done = job?.blocks.filter(b => b.answer).length ?? 0;
  return <Page title="Beste Clips finden" back={'/video/' + id} right={<a class="btn sm" href="#/mehr/suche">Einstellungen</a>}>
    {err && <Note level="fehler">{err} <a href={'#/video/' + id}>Zum Video</a></Note>}
    {job && auto && <section class="card"><h2>{s.brain === 'lokal' ? 'Suche mit dem Modell auf diesem Gerät' : 'Suche mit deinem API-Key'}</h2>{s.brain === 'lokal' ? <Note level="warnung">Versuchsweise und deutlich schwächer als Claude. Jeder Block wird dreimal geprüft.</Note> : <Note level="warnung">Diese Suche kostet Geld auf deinem Anthropic-Konto. Nur der Text wird gesendet, nie das Video.</Note>}{a ? <><Bar p={a.p} /><p>{a.text}</p><p class="mute small">Bitte App offen lassen.</p><button onClick={cancelAuto}>Anhalten</button></> : <button class="primary big" onClick={act(async () => { const r = await runAuto(v); toast(r.best === 1 ? 'Ein Clip gefunden' : `${r.best} Clips gefunden`); go('/pruefen/' + id); })}>{done ? 'Weitersuchen' : 'Suche starten'}</button>}</section>}
    {job && !auto && <>
      <div class="col"><div class="row between"><b>{all ? 'Endrunde' : `Block ${cur! + 1} von ${job.blocks.length}`}</b><span class="mute">{done} fertig · {job.found.length} Vorschläge</span></div><Bar p={done / (job.blocks.length + 1)} /></div>
      <div class="two"><div class="col">
        {cur != null && cur >= 0 && !(all && cur === -1) ? <Bridge key={cur} label={`Block ${cur + 1} von ${job.blocks.length} (${fmt(job.blocks[cur]!.start)}–${fmt(job.blocks[cur]!.end)})`} prompt={prompt} skip={() => act(async () => { const j = await skipBlock(job, cur); setJ(j); setCur(j.blocks.findIndex(b => !b.answer)); })()} onAnswer={async raw => { const j = await submitBlock(job, cur, raw), n = j.blocks[cur]!; toast(n.answer!.length ? `${n.answer!.length} ${n.answer!.length === 1 ? 'Vorschlag' : 'Vorschläge'} übernommen` + (n.problems.length ? `, ${n.problems.length} unbrauchbar` : '') : 'Hier war nichts stark genug. Weiter geht’s.'); setJ(j); setCur(j.blocks.findIndex(b => !b.answer)); }} />
          : all && fin && (fin.finalists.length ? <><Bridge label={`Endrunde: ${fin.finalists.length} Finalisten vergleichen`} prompt={fprompt} onAnswer={raw => finish(raw)} /><button class="ghost" onClick={act(() => finish(null))}>Ohne Endrunde fertig stellen</button></> : <section class="card"><h2>Kein Finalist</h2><p>In keinem Block war etwas stark genug.</p><button class="primary" onClick={act(() => finish(null))}>Aussortierte ansehen</button></section>)}
      </div><details class="card" open={innerWidth > 820}><summary>Alle Blöcke</summary><div class="list">{job.blocks.map((b, i) => <div key={i}><span class="grow">Block {i + 1}<br /><span class="mute small num">{fmt(b.start)}–{fmt(b.end)}{b.problems.length ? ` · ${b.problems[0]}` : ''}</span></span>{b.answer ? <><span class="pill gut">✓ {b.answer.length}</span><button class="sm" onClick={() => setCur(i)}>Neu</button></> : <button class="sm" disabled={cur === i} onClick={() => setCur(i)}>Öffnen</button>}</div>)}</div></details></div>
    </>}
  </Page>;
}
