import { signal } from '@preact/signals';
import type { Signals, Transcript, VideoRecord, Word } from '../core/types';
import { FORMAT_VERSION } from '../core/types';
import { emptySignals, finishSignals, packRegions, secondFeatures, type Region } from '../core/signals';
import { allWords, cleanWords, wordsToSegments } from '../core/transcript';
import { listen } from '../core/listen';
import { chatSignal } from '../core/chat';
import { get, patch, put, settings } from '../data/db';
import { awake, caps, detect, whisperPlan, type WhisperPlan } from './capabilities';
import { getPcm } from './audio';
import { fileOf } from './source';
import { asset, media, whisper } from './remotes';

export interface Progress { video: string; stage: 'modell' | 'text' | 'bilder'; done: number; total: number; eta: number | null; text: string; mb?: [number, number] }
export const progress = signal<Progress | null>(null);
export const analysisError = signal<{ video: string; text: string } | null>(null);
let ac: AbortController | null = null;
export const cancelAnalysis = () => ac?.abort();
const CHUNK = 60, RATE = 16000;
const sleep = (ms: number, s: AbortSignal) => new Promise<void>((r, j) => { const t = setTimeout(r, ms); s.addEventListener('abort', () => { clearTimeout(t); j(new DOMException('Abgebrochen', 'AbortError')); }, { once: true }); });
export async function modelCached(p: WhisperPlan): Promise<boolean> { try { const c = await caches.open('transformers-cache'); return (await c.keys()).some(k => k.url.includes(p.model.id + '/') && k.url.includes(p.device === 'webgpu' ? 'encoder_model.onnx' : 'encoder_model_quantized.onnx')); } catch { return false; } }
export async function loadWhisper(p: WhisperPlan, s?: AbortSignal, on?: (l: number, t: number) => void): Promise<void> {
  const base = asset(''); try { await whisper.call('load', { base, model: p.model.id, device: p.device, dtype: p.dtype, threads: p.threads }, { signal: s, onProgress: x => on?.(x.loaded, x.total) }); }
  catch (e: any) { if (e.name === 'AbortError') { whisper.stop(); throw e; } if (p.device === 'webgpu') { // Grafikchip macht nicht mit → Prozessor
      console.warn('WebGPU', e); whisper.stop(); Object.assign(p, { device: 'wasm', dtype: 'q8', mb: p.model.wasm }); return loadWhisper(p, s, on); }
    if (/fetch|network|load failed/i.test(e.message)) throw new Error('Das Sprachmodell konnte nicht geladen werden. Bitte die Internetverbindung prüfen und noch einmal starten.'); if (/backend|wasm|module script/i.test(e.message)) throw new Error(`Die Spracherkennung konnte nicht starten. Schließe die App ganz, öffne sie neu und versuche es noch einmal. Hilft das nicht, schick mir diesen Text: ${e.message}`); throw e; }
}
/** Hauptablauf: Ton in 60-Sekunden-Stücken → Sprache finden → Text → Signale. Nach jedem Stück wird gespeichert. */
export async function analyze(v: VideoRecord): Promise<void> {
  if (ac) throw new Error('Es läuft schon eine Analyse. Bitte warten oder abbrechen.'); const file = fileOf(v.id); if (!file) throw new Error('Bitte das Video zuerst wieder auswählen.'); if (!v.audio_tracks) throw new Error('Das Video hat keinen Ton. Ohne Sprache kann die App keine Clips finden.');
  ac = new AbortController(); const s = ac.signal; analysisError.value = null;
  try { await awake(() => work(v, file, s)); } catch (e: any) { if (e.name !== 'AbortError') analysisError.value = { video: v.id, text: e.message }; throw e; /* auch Abbruch weitergeben, sonst hielte die Seite es für fertig */ } finally { ac = null; progress.value = null; }
}
async function work(v: VideoRecord, file: File, s: AbortSignal): Promise<void> {
  const c = caps.value ?? await detect(), plan = whisperPlan(c), [from, to] = v.range, total = to - from, set = (p: Partial<Progress>) => { progress.value = { video: v.id, stage: 'text', done: 0, total, eta: null, text: '', ...progress.value, ...p }; };
  let tr: Transcript & { id: string } = (await get('transcripts', v.id)) ?? { id: v.id, version: FORMAT_VERSION, language: v.language, duration: v.duration, model: plan.model.id.split('/')[1]!, source: v.name, segments: [] };
  let sig: Signals & { id: string } = (await get('signals', v.id)) ?? { id: v.id, ...emptySignals(from) }, at = v.analyzed_to ?? from;
  if (sig.start !== from || at < from || at > to + 1 || tr.model === 'srt-import' && v.analyzed_to == null) { sig = { id: v.id, ...emptySignals(from) }; at = from; }
  const imported = tr.model === 'srt-import' || tr.model === 'import'; if (at <= from && !imported) tr = { ...tr, segments: [] };
  if (!imported) { set({ stage: 'modell', text: 'Sprachmodell wird vorbereitet' }); await loadWhisper(plan, s, (l, t) => set({ stage: 'modell', mb: [l, t], text: 'Sprachmodell wird geladen (nur beim ersten Mal)' })); }
  const track = v.mic_track ?? v.audio_track, t0 = performance.now(), at0 = at; let work = 0;
  while (at < to - 0.05) {
    if (s.aborted) throw new DOMException('Abgebrochen', 'AbortError');
    const end = Math.min(to, at + CHUNK), sp = (performance.now() - t0) / 1000; set({ stage: 'text', done: at - from, mb: undefined, eta: at > at0 ? sp / (at - at0) * (to - at) : null, text: imported ? 'Lautstärke wird gemessen' : 'Sprache wird zu Text' }); const w0 = performance.now();
    const [pcm] = await getPcm(file, track, at, end, { rate: RATE, mono: true, signal: s }); if (!pcm) throw new Error('Der Ton konnte nicht gelesen werden.');
    const { regions } = await whisper.call<{ regions: Region[] }>('vad', { base: asset(''), pcm, device: plan.device, threads: plan.threads }, { signal: s });
    // Spricht jemand über die Stück-Grenze hinweg, beginnt das nächste Stück erst bei diesem Satz.
    let stop = end; const last = regions.at(-1); if (!imported && last && end < to && last.e > end - at - 0.4 && last.s > 20) { const cut = Math.floor(last.s); if (cut >= 20) { stop = at + cut; } }
    const use = regions.filter(r => at + r.s < stop).map(r => ({ s: r.s, e: Math.min(r.e, stop - at + 0.3) }));
    const hear = async (s1: number, e1: number, floor: number) => { const part = pcm.slice(Math.floor(s1 * RATE), Math.ceil(e1 * RATE)); if (part.length < RATE * 0.25) return []; const x = await whisper.call<{ words: Word[] }>('transcribe', { pcm: part, offset: at + s1, language: v.language }, { transfer: [part.buffer], signal: s }); return cleanWords(x.words, Math.max(at + s1, floor), at + e1); };
    if (!imported) for (const r of packRegions(use)) {
      const floor = tr.segments.at(-1)?.end ?? 0, ws = await listen({ s: at + r.s, e: at + r.e }, use.map(q => ({ s: at + q.s, e: at + q.e })), (x, y) => hear(x - at, y - at, floor));
      tr.segments = [...tr.segments, ...wordsToSegments(ws, tr.segments.length)];
    }
    const f = secondFeatures(pcm.subarray(0, Math.round((stop - at) * RATE)), RATE, regions); sig.loudness_db.push(...f.loudness_db); sig.laugh.push(...f.laugh); sig.speech.push(...f.speech); at = stop;
    await put('transcripts', tr); await put('signals', sig); await patch('videos', v.id, { analyzed_to: at }); work += performance.now() - w0;
    if (settings.value.cool_down && work > 20000) { await sleep(Math.min(6000, work * 0.08), s); work = 0; }
  }
  if (settings.value.scene_scan && v.video_codec) { set({ stage: 'bilder', done: 0, total: 1, eta: null, text: 'Bildwechsel werden gesucht' }); sig.scene = await media.call('scenes', { file, start: from, end: to }, { signal: s, onProgress: p => set({ done: p }) }).catch(e => { if (e.name === 'AbortError') throw e; return undefined; }); }
  const chat = await get('chat', v.id); if (chat) sig.chat = chatSignal(chat.times, from, sig.loudness_db.length);
  finishSignals(sig, allWords(tr)); await put('signals', sig); await patch('videos', v.id, { analysis_done: true, analyzed_to: to }); whisper.stop(); // Speicher freigeben
  if (!tr.segments.length) throw new Error('In diesem Abschnitt wurde keine Sprache erkannt. Stimmt die Tonspur und die Sprache?');
}
