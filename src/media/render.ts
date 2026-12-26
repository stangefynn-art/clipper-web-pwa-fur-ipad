import { signal } from '@preact/signals';
import type { Campaign, Clip, RenderRecord, Transcript, Variant, VideoRecord } from '../core/types';
import { clipParts, makeEdl, mapWords, srcToOut, trimPauses } from '../core/edl';
import { buildPages, censor, isProfane, type Box } from '../core/captions';
import { DEFAULT_REGIONS, outSize, type TrackPoint } from '../core/layout';
import { allWords, wordsIn } from '../core/transcript';
import { qcReport } from '../core/qc';
import { outToSrc } from '../core/edl';
import { compose, drawText, specAt, union, type Plan } from '../core/compose';
import { del, get, put, settings, table } from '../data/db';
import { readFile, removeFile, writeFile } from '../data/files';
import { awake, caps, detect, recorderMime, renderRoute, type Route } from './capabilities';
import { decodeWhole, getPcm } from './audio';
import { fileOf } from './source';
import { trackFace } from './face';
import { media, render as rw } from './remotes';
import { exec, ffmpeg, mountInput, stopFfmpeg } from './ffmpeg';

export const RATE = 48000;
export interface RenderState { clip: string; variant: Variant; step: string; p: number; eta: number | null; route: Route | null }
export const renderState = signal<RenderState | null>(null);
export const renderQueue = signal<{ clip: string; variant: Variant }[]>([]);
export const renderErrors = signal<Record<string, string>>({});
let ac: AbortController | null = null;
export const cancelRender = () => { renderQueue.value = []; ac?.abort(); };

/** Übersetzt Clip + Einstellungen in einen Zeichenplan. Wird auch von der Vorschau benutzt. */
export function makePlan(c: Clip, v: VideoRecord, tr: Transcript | null, variant: Variant, camp: Campaign | null, track: TrackPoint[] = [], beats: number[] = []): Plan {
  const s = settings.value, fx = c.effects, words = allWords(tr); let parts = clipParts(c); if (fx.trim_pauses) parts = trimPauses(parts, words); const teaser = fx.teaser && fx.teaser.e > fx.teaser.s ? [fx.teaser] : [], edl = makeEdl([...teaser, ...parts]), from = teaser.length;
  const cap = c.captions_on ? c.caption_words ?? parts.flatMap(p => wordsIn(words, p.s, p.e)) : [], ew = mapWords(edl, cap), prof = camp?.profanity ?? 'unveraendert', shown = prof === 'unveraendert' ? ew : ew.map(w => isProfane(w.w, s.profanity_words) ? { ...w, w: censor(w.w) } : w);
  const o = (t: number) => srcToOut(edl, t, from), pt = o(c.punchline_t), { W, H } = outSize(variant), zooms = fx.zooms.on ? (fx.zooms.at.length ? fx.zooms.at.map(o).filter((x): x is number => x != null) : pt != null ? [Math.max(0, pt - 0.1)] : []) : [];
  const template = variant === 'meme' ? 'meme_1x1' : c.template && c.template !== 'meme_1x1' ? c.template : s.template;
  return { variant, W, H, fps: s.fps, bitrate: s.bitrate, edl, src_w: v.width, src_h: v.height, template, regions: s.regions[v.streamer || '_'] ?? DEFAULT_REGIONS, pages: buildPages(shown), safe: s.safe[variant], style: s.caption, hook: variant !== 'meme' && fx.hook_text ? (fx.hook_text_value || c.hook) : null, meme: variant === 'meme' ? (fx.meme_text || c.title) : null, switches: fx.layout_switches.map(x => ({ t: x.t <= 0 ? 0 : o(c.start + x.t) ?? Infinity, layout: x.layout })), zooms: [...zooms, ...(fx.beat_zooms ? beats.filter((_, i) => i % 4 === 0) : [])], freeze: fx.freeze.on ? pt : null, track };
}
export async function makeAudio(c: Clip, v: VideoRecord, file: File, plan: Plan, camp: Campaign | null, tr: Transcript | null, signal?: AbortSignal): Promise<{ ch: Float32Array[]; before: number; after: number; beats: number[] }> {
  if (!v.audio_tracks) return { ch: [], before: -Infinity, after: -Infinity, beats: [] }; const s = settings.value, a = Math.max(0, Math.min(...plan.edl.parts.map(p => p.s)) - 0.3), b = Math.min(v.duration, Math.max(...plan.edl.parts.map(p => p.e)) + 0.3), fx = c.effects;
  // Bei getrennten Spuren: Sprache = gewählte Mikrofonspur, alles andere gilt als Spielton
  const idx = v.mic_track != null && v.audio_tracks > 1 ? [v.mic_track, ...Array.from({ length: v.audio_tracks }, (_, i) => i).filter(i => i !== v.mic_track)] : [v.audio_track], tracks: any[] = [];
  for (const [k, i] of idx.entries()) { const ch = await getPcm(file, i, a, b, { rate: RATE, signal }); if (ch.length) tracks.push({ ch, role: idx.length > 1 ? k ? 'spiel' : 'sprache' : 'mix' }); } if (!tracks.length) throw new Error('Der Ton konnte nicht gelesen werden.');
  const words = mapWords(plan.edl, plan.edl.parts.flatMap(p => wordsIn(allWords(tr), p.s, p.e)).filter((w, i, l) => l.indexOf(w) === i)), speech: { s: number; e: number }[] = []; for (const w of words) { const l = speech.at(-1); if (l && w.s - l.e < 0.5) l.e = Math.max(l.e, w.e); else speech.push({ s: w.s, e: w.e }); }
  const mute = camp?.profanity === 'stumm' ? words.filter(w => isProfane(w.w, s.profanity_words)).map(w => ({ s: w.s - 0.04, e: w.e + 0.04 })) : [], lib = table('music').value, load = async (id: string) => { const m = lib.find(x => x.id === id), f = m && await readFile(m.file); return f ? decodeWhole(f, RATE) : null; };
  const sfx: any[] = []; for (const f of fx.sfx) { const ch = await load(f.id), t = srcToOut(plan.edl, c.start + f.t, fx.teaser ? 1 : 0); if (ch && t != null) sfx.push({ ch, t }); } let music = null; if (fx.music_id) { if (camp && camp.music === 'verboten') throw new Error(`Die Kampagne „${camp.name}“ erlaubt keine Musik. Bitte die Musik ausschalten.`); const ch = await load(fx.music_id); if (ch) music = { ch, db: fx.music_db }; }
  if (fx.voice.on && camp?.voice_effects === 'verboten') throw new Error(`Die Kampagne „${camp.name}“ erlaubt keine Stimm-Effekte. Bitte den Effekt ausschalten.`);
  return media.call('clipAudio', { tracks, base: a, edl: plan.edl, rate: RATE, target: s.lufs, speech, duckGame: s.duck_game, mute, voice: fx.voice.on ? fx.voice.points : null, clipStart: c.start, music, sfx }, { signal });
}
export const keyOf = (c: string, v: Variant) => `${c}|${v}`;
export function enqueue(clip: string, variants: Variant[]): void { const cur = renderState.value; for (const variant of variants) if (!renderQueue.value.some(q => q.clip === clip && q.variant === variant) && !(cur?.clip === clip && cur.variant === variant)) renderQueue.value = [...renderQueue.value, { clip, variant }]; void pump(); }
let pumping = false;
async function pump(): Promise<void> {
  if (pumping) return; pumping = true;
  try { await awake(async () => { while (renderQueue.value.length) { const [q, ...r] = renderQueue.value; renderQueue.value = r; const k = keyOf(q!.clip, q!.variant), { [k]: _, ...e } = renderErrors.value; renderErrors.value = e; try { await renderClip(q!.clip, q!.variant); } catch (err: any) { if (err.name !== 'AbortError') { console.error(err); renderErrors.value = { ...renderErrors.value, [k]: err.message }; } } } }); } finally { pumping = false; renderState.value = null; }
}
export async function renderClip(clipId: string, variant: Variant, force?: Route): Promise<RenderRecord> {
  ac = new AbortController(); const sg = ac.signal, c = table('clips').value.find(x => x.id === clipId)!, v = table('videos').value.find(x => x.id === c.video_id); if (!v) throw new Error('Das Original-Video ist nicht mehr in der Liste.'); const file = fileOf(v.id); if (!file) throw new Error(`Bitte „${v.name}“ erneut auswählen, dann geht es weiter.`); if (!v.width) throw new Error('Diese Datei hat kein Bild.');
  const camp = table('campaigns').value.find(x => x.id === c.campaign_id) ?? null, tr = (await get('transcripts', v.id)) ?? null, cp = caps.value ?? await detect(), t0 = performance.now(), st = (step: string, p: number, route: Route | null = null, eta: number | null = null) => { renderState.value = { clip: clipId, variant, step, p, route, eta }; }; st('Ton wird vorbereitet', 0);
  let plan = makePlan(c, v, tr, variant, camp); const probe = await media.call('probe', { file }).catch(() => null), route = force ?? renderRoute(cp, !!probe?.video?.canDecode); if (!route) throw new Error('Dieses Gerät kann keine Videos erstellen. Bitte iPadOS aktualisieren.');
  const audio = await makeAudio(c, v, file, plan, camp, tr, sg); let track: TrackPoint[] = [];
  if (plan.template === 'vollbild_zentriert' && settings.value.face_tracking && probe?.video?.canDecode && !force) { st('Gesicht wird gesucht', 0, route); track = await trackFace(file, plan.edl.parts, sg).catch(e => { if (e.name === 'AbortError') throw e; return []; }); }
  plan = makePlan(c, v, tr, variant, camp, track, audio.beats); const name = `clip_${clipId}_${variant}_${Date.now().toString(36)}.mp4`, r0 = performance.now(), on = (p: number) => { const el = (performance.now() - r0) / 1000; st('Video wird erstellt', p, route, p > 0.05 ? el / p * (1 - p) : null); }; on(0);
  let box: Box | null = null, mime = 'video/mp4', used: Route = route, done: Blob | null = null;
  if (route === 'webcodecs') { try { const r = await rw.call('render', { file, plan, audio: audio.ch, rate: RATE, name }, { signal: sg, onProgress: on }); box = r.box; done = r.blob; } catch (e: any) { if (e.name === 'AbortError' || force) throw e; console.warn('Schneller Weg fehlgeschlagen', e); used = cp.recorder ? 'recorder' : 'ffmpeg'; } }
  if (done) await writeFile(name, done); // außerhalb des try: Scheitert nur das Speichern, hilft kein anderer Render-Weg
  if (used === 'recorder') { const r = await recordRealtime(file, plan, audio.ch, sg, on); box = r.box; mime = r.blob.type; await writeFile(name, r.blob); } else if (used === 'ffmpeg') { const r = await renderFf(file, plan, audio.ch, sg, on); box = r.box; await writeFile(name, r.blob); }
  st('Qualität wird geprüft', 1, used); const out = await readFile(name); if (!out || out.size < 1000) throw new Error('Das fertige Video ist leer. Bitte noch einmal versuchen.');
  let ins = await media.call('inspect', { file: out, pcm: null }); if (ins.needs_pcm) ins = await media.call('inspect', { file: out, pcm: await getPcm(out, 0, 0, ins.duration, { rate: RATE }) });
  const qc = qcReport({ ...ins, variant, expected: plan.edl.duration, target_lufs: settings.value.lufs, caption_box: box, safe: plan.safe, max_length: Math.min(camp?.max_length ?? Infinity, variant === 'meme' ? 60 : settings.value.max_length[variant]), captions_expected: plan.pages.length > 0 });
  const rec: RenderRecord = { id: keyOf(clipId, variant), clip_id: clipId, video_id: v.id, variant, file: name, mime, bytes: out.size, duration: ins.duration, width: ins.width, height: ins.height, route: used, created_at: new Date().toISOString(), qc, qc_confirmed: false, sheet: ins.sheet, title: c.title, beats: audio.beats };
  const old = table('renders').value.find(r => r.id === rec.id); await put('renders', rec); if (old && old.file !== name) await removeFile(old.file); console.info(`Clip fertig: ${used}, ${((performance.now() - t0) / 1000).toFixed(1)} s für ${ins.duration.toFixed(1)} s`); return rec;
}
export async function deleteRender(id: string): Promise<void> { const r = table('renders').value.find(x => x.id === id); if (r) { await removeFile(r.file); await del('renders', id); } }

/** Weg b: spielt den Clip ab und nimmt die Leinwand in Echtzeit auf. */
async function recordRealtime(file: File, plan: Plan, audio: Float32Array[], sg: AbortSignal, on: (p: number) => void): Promise<{ blob: Blob; box: Box | null }> {
  const mime = recorderMime(); if (!mime) throw new Error('Dieses Gerät kann keine Videos aufnehmen.'); const url = URL.createObjectURL(file), vid = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto', src: url }), cv = Object.assign(document.createElement('canvas'), { width: plan.W, height: plan.H }); cv.style.cssText = vid.style.cssText = 'position:fixed;left:0;top:0;width:2px;height:2px;opacity:.01;pointer-events:none'; document.body.append(vid, cv);
  const ctx = cv.getContext('2d', { alpha: false })!, au = new AudioContext({ sampleRate: RATE }); let box: Box | null = null;
  try {
    await new Promise<void>((r, j) => { vid.onloadeddata = () => r(); vid.onerror = () => j(new Error('Der Browser kann dieses Video nicht abspielen.')); vid.load(); }); const seek = (t: number) => new Promise<void>(r => { if (Math.abs(vid.currentTime - t) < 0.01) return r(); const to = setTimeout(r, 4000); vid.onseeked = () => { clearTimeout(to); r(); }; vid.currentTime = t; });
    await seek(plan.edl.parts[0]!.s); box = compose(ctx, vid, vid.videoWidth, vid.videoHeight, plan, 0); await au.resume(); const dest = au.createMediaStreamDestination(), src = au.createBufferSource(); if (audio.length) { const b = au.createBuffer(audio.length, audio[0]!.length, RATE); audio.forEach((c, i) => b.copyToChannel(c as any, i)); src.buffer = b; src.connect(dest); }
    const stream = cv.captureStream(plan.fps); if (audio.length) stream.addTrack(dest.stream.getAudioTracks()[0]!); const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: plan.bitrate * 1e6, audioBitsPerSecond: 160000 }), chunks: Blob[] = []; rec.ondataavailable = e => { if (e.data.size) chunks.push(e.data); }; const done = new Promise<void>((r, j) => { rec.onstop = () => r(); rec.onerror = () => j(new Error('Die Aufnahme wurde vom Gerät abgebrochen.')); });
    rec.start(1000); const t0 = au.currentTime + 0.05; if (audio.length) src.start(t0); let part = 0; await vid.play();
    await new Promise<void>((res, rej) => { const tick = () => { if (sg.aborted) return rej(new DOMException('Abgebrochen', 'AbortError')); if (document.hidden) return rej(new Error('Die App war im Hintergrund, die Aufnahme ist unvollständig. Bitte die App offen lassen und neu starten.')); const t = Math.max(0, au.currentTime - t0); if (t >= plan.edl.duration) return res();
      let o = 0, k = 0; for (; k < plan.edl.parts.length - 1 && t >= o + plan.edl.parts[k]!.e - plan.edl.parts[k]!.s; k++) o += plan.edl.parts[k]!.e - plan.edl.parts[k]!.s; const want = outToSrc(plan.edl, t); if (k !== part || Math.abs(vid.currentTime - want) > 0.35) { part = k; if (!vid.seeking) vid.currentTime = want + 0.05; }
      if (plan.freeze != null && t >= plan.freeze && t < plan.freeze + 0.7) { /* Standbild: altes Bild behalten */ } else if (!vid.seeking) box = union(box, compose(ctx, vid, vid.videoWidth, vid.videoHeight, plan, t)); on(t / plan.edl.duration); requestAnimationFrame(tick); }; tick(); });
    rec.stop(); await done; return { blob: new Blob(chunks, { type: mime.split(';')[0] }), box };
  } finally { vid.pause(); vid.removeAttribute('src'); vid.load(); vid.remove(); cv.remove(); URL.revokeObjectURL(url); void au.close(); }
}
/** WAV für den Notweg */
function wav(ch: Float32Array[]): Uint8Array { const n = ch[0]!.length, c = ch.length, b = new DataView(new ArrayBuffer(44 + n * c * 2)), w = (o: number, s: string) => [...s].forEach((x, i) => b.setUint8(o + i, x.charCodeAt(0))); w(0, 'RIFF'); b.setUint32(4, 36 + n * c * 2, true); w(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, c, true); b.setUint32(24, RATE, true); b.setUint32(28, RATE * c * 2, true); b.setUint16(32, c * 2, true); b.setUint16(34, 16, true); w(36, 'data'); b.setUint32(40, n * c * 2, true); for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) b.setInt16(44 + (i * c + k) * 2, Math.max(-1, Math.min(1, ch[k]![i]!)) * 32767, true); return new Uint8Array(b.buffer); }
/** Weg c: ffmpeg.wasm. Texte kommen als durchsichtige Bilder, Zooms und Gesichtsverfolgung entfallen. */
async function renderFf(file: File, plan: Plan, audio: Float32Array[], sg: AbortSignal, on: (p: number) => void): Promise<{ blob: Blob; box: Box | null }> {
  const D = plan.edl.duration; if (D > 90) throw new Error('Der Notweg schafft nur kurze Clips bis 90 Sekunden.'); const ab = () => stopFfmpeg(); sg.addEventListener('abort', ab, { once: true });
  try {
    const f = await ffmpeg(), p = await mountInput(file), cv = document.createElement('canvas'); cv.width = plan.W; cv.height = plan.H; const g = cv.getContext('2d')!; let box: Box | null = null; const cuts = new Set<number>([0, D]); if (plan.hook) cuts.add(Math.min(D, 3)); for (const q of plan.pages) { cuts.add(q.s); cuts.add(Math.min(D, q.e)); for (const w of q.words) cuts.add(w.s); } for (const s of plan.switches) if (isFinite(s.t)) cuts.add(s.t);
    const ts = [...cuts].filter(t => t >= 0 && t <= D).sort((a, b) => a - b).filter((t, i, l) => !i || t - l[i - 1]! > 0.03); let list = 'ffconcat version 1.0\n'; await f.createDir('/t').catch(() => {}); for (let i = 0; i < ts.length - 1; i++) { g.clearRect(0, 0, plan.W, plan.H); box = union(box, drawText(g, plan, ts[i]! + 0.001)); const b = await new Promise<Blob>(r => cv.toBlob(x => r(x!), 'image/png')); await f.writeFile(`/t/${i}.png`, new Uint8Array(await b.arrayBuffer())); list += `file ${i}.png\nduration ${(ts[i + 1]! - ts[i]!).toFixed(3)}\n`; if (i === ts.length - 2) list += `file ${i}.png\n`; }
    await f.writeFile('/t/l.txt', list); if (audio.length) await f.writeFile('/a.wav', wav(audio)); const parts = plan.edl.parts, ins = parts.flatMap(q => ['-ss', q.s.toFixed(3), '-t', (q.e - q.s).toFixed(3), '-i', p]); if (sg.aborted) throw new DOMException('Abgebrochen', 'AbortError');
    let fc = parts.map((_, i) => `[${i}:v:0]fps=${plan.fps},setpts=PTS-STARTPTS[p${i}]`).join(';') + `;${parts.map((_, i) => `[p${i}]`).join('')}concat=n=${parts.length}:v=1:a=0[src]`; const sws = plan.variant === 'meme' ? plan.switches.filter(s => isFinite(s.t)) : [], specs = (sws.length ? sws.map(s => s.t) : [0]).map(t => specAt(plan, t + 0.001)), e = (n: number) => Math.max(2, Math.round(n / 2) * 2), np = specs.reduce((a, s) => a + s.panels.length + 1, 0); fc += `;[src]split=${np}${Array.from({ length: np }, (_, i) => `[s${i}]`).join('')}`; let k = 0, cur = '';
    specs.forEach((sp, si) => { const en = sws.length ? `:enable='between(t,${sws[si]!.t.toFixed(3)},${(sws[si + 1]?.t ?? D + 1).toFixed(3)})'` : ''; const bg = k++; fc += sp.bg === 'unscharf' ? `;[s${bg}]scale=72:128:force_original_aspect_ratio=increase,crop=72:128,boxblur=4,scale=${sp.W}:${sp.H},eq=brightness=-0.15,setsar=1[b${si}]` : `;[s${bg}]scale=${sp.W}:${sp.H},drawbox=t=fill:color=black,setsar=1[b${si}]`; if (si) { fc += `;[${cur}][b${si}]overlay=0:0${en}[x${si}]`; cur = `x${si}`; } else cur = 'b0'; sp.panels.forEach((q, i) => { const n = k++; fc += `;[s${n}]crop=iw*${q.src.w.toFixed(5)}:ih*${q.src.h.toFixed(5)}:iw*${q.src.x.toFixed(5)}:ih*${q.src.y.toFixed(5)},scale=${e(q.dst.w)}:${e(q.dst.h)},setsar=1[q${n}];[${cur}][q${n}]overlay=${Math.round(q.dst.x)}:${Math.round(q.dst.y)}${en}[o${si}_${i}]`; cur = `o${si}_${i}`; }); });
    fc += `;[${parts.length}:v]format=rgba[txt];[${cur}][txt]overlay=0:0:eof_action=repeat,format=yuv420p[v]`; await exec([...ins, '-f', 'concat', '-safe', '0', '-i', '/t/l.txt', ...(audio.length ? ['-i', '/a.wav'] : []), '-filter_complex', fc, '-map', '[v]', ...(audio.length ? ['-map', `${parts.length + 1}:a`, '-c:a', 'aac', '-b:a', '160k'] : []), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '22', '-r', String(plan.fps), '-t', D.toFixed(3), '-movflags', '+faststart', '/out.mp4'], t => on(Math.min(1, t / D)));
    const d = await f.readFile('/out.mp4') as Uint8Array; return { blob: new Blob([d.slice()], { type: 'video/mp4' }), box };
  } catch (x) { if (sg.aborted) throw new DOMException('Abgebrochen', 'AbortError'); throw x; } finally { sg.removeEventListener('abort', ab); stopFfmpeg(); }
}
