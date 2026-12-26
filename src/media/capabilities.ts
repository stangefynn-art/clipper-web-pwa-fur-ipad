import { signal } from '@preact/signals';
import { canDecodeAudio, canDecodeVideo, canEncodeAudio, canEncodeVideo } from 'mediabunny';
import { kvGet, kvSet, settings } from '../data/db';

/** Ergebnis der Fähigkeitsprüfung. Alle Teile der App richten sich danach. */
export interface Caps {
  webgpu: boolean; gpu_f16: boolean; gpu_max_buffer: number; gpu_name: string;
  video_encoder: boolean; h264_encode: boolean; video_decoder: boolean; h264_decode: boolean; hevc_decode: boolean; audio_decoder: boolean; audio_encoder: boolean;
  recorder: string | null; opfs: boolean; opfs_write: 'worker' | 'main' | 'nein'; idb: boolean; quota: number; usage: number; persisted: boolean;
  share_files: boolean; clipboard_write: boolean; clipboard_read: boolean; wake_lock: boolean; workers: boolean; sab: boolean; offscreen: boolean; cores: number; screen: string; standalone: boolean; file_handles: boolean;
}
export interface Bench { decode_x: number | null; audio_x: number | null; whisper_x: number | null; whisper_model: string | null; render_x: number | null; at: string; notes: string[] }
export const caps = signal<Caps | null>(null);
export const bench = signal<Bench | null>(null);
const t = async <T>(f: () => Promise<T> | T, d: T): Promise<T> => { try { return await Promise.race([Promise.resolve(f()), new Promise<T>(r => setTimeout(() => r(d), 5000))]); } catch { return d; } };

export function recorderMime(): string | null {
  if (typeof MediaRecorder === 'undefined') return null;
  for (const m of ['video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm']) if (MediaRecorder.isTypeSupported(m)) return m;
  return null;
}
export async function detect(): Promise<Caps> {
  const gpu = await t(async () => { const a = await navigator.gpu?.requestAdapter(); return a ? { ok: true, f16: a.features.has('shader-f16'), max: a.limits.maxBufferSize, name: [(a as any).info?.vendor, (a as any).info?.architecture].filter(Boolean).join(' ') } : null; }, null);
  const est = await t(() => navigator.storage.estimate(), {} as StorageEstimate);
  const opfs = await t(async () => { const d = await navigator.storage.getDirectory(); const h = await d.getFileHandle('.test', { create: true }); return { ok: true, main: 'createWritable' in h }; }, null);
  const probeFile = () => new File([new Uint8Array(10)], 't.mp4', { type: 'video/mp4' });
  const c: Caps = {
    webgpu: !!gpu?.ok, gpu_f16: !!gpu?.f16, gpu_max_buffer: gpu?.max ?? 0, gpu_name: gpu?.name ?? '',
    video_encoder: typeof VideoEncoder !== 'undefined', h264_encode: await t(() => canEncodeVideo('avc', { width: 1080, height: 1920, bitrate: 8e6 }), false),
    video_decoder: typeof VideoDecoder !== 'undefined', h264_decode: await t(() => canDecodeVideo('avc'), false), hevc_decode: await t(() => canDecodeVideo('hevc'), false),
    audio_decoder: await t(() => canDecodeAudio('aac', { numberOfChannels: 2, sampleRate: 48000 }), false), audio_encoder: await t(() => canEncodeAudio('aac', { numberOfChannels: 2, sampleRate: 48000, bitrate: 160000 }), false),
    recorder: recorderMime(), opfs: !!opfs?.ok, opfs_write: opfs?.ok ? opfs.main ? 'main' : 'worker' : 'nein', idb: typeof indexedDB !== 'undefined', quota: est.quota ?? 0, usage: est.usage ?? 0, persisted: await t(() => navigator.storage.persisted(), false),
    share_files: await t(() => !!navigator.canShare?.({ files: [probeFile()] }), false), clipboard_write: !!navigator.clipboard?.writeText, clipboard_read: !!navigator.clipboard?.readText, wake_lock: 'wakeLock' in navigator,
    workers: typeof Worker !== 'undefined', sab: typeof SharedArrayBuffer !== 'undefined' && !!self.crossOriginIsolated, offscreen: typeof OffscreenCanvas !== 'undefined' && await t(() => !!new OffscreenCanvas(2, 2).getContext('2d'), false),
    cores: navigator.hardwareConcurrency || 2, screen: `${screen.width}×${screen.height} @${devicePixelRatio}`, standalone: matchMedia('(display-mode: standalone)').matches || !!(navigator as any).standalone, file_handles: 'showOpenFilePicker' in window,
  };
  caps.value = c; return c;
}
export async function loadBench(): Promise<void> { bench.value = await kvGet<Bench>('bench') ?? null; }
export async function saveBench(b: Bench): Promise<void> { bench.value = b; await kvSet('bench', b); }

export interface WhisperModel { id: string; label: string; hint: string; gpu: number; wasm: number }
/** Größen in MB, am 26.12.2026 bei Hugging Face abgelesen (gpu: Encoder fp32 + Decoder q4, wasm: beide 8 Bit). */
export const MODELS: WhisperModel[] = [
  { id: 'onnx-community/whisper-tiny_timestamped', label: 'Klein', hint: 'schnell, macht mehr Fehler', gpu: 120, wasm: 41 },
  { id: 'onnx-community/whisper-base_timestamped', label: 'Mittel', hint: 'guter Kompromiss', gpu: 206, wasm: 77 },
  { id: 'onnx-community/whisper-small_timestamped', label: 'Genau', hint: 'beste Texte, braucht ein neueres iPad', gpu: 586, wasm: 249 },
];
export interface WhisperPlan { model: WhisperModel; device: 'webgpu' | 'wasm'; dtype: any; asyncify: boolean; threads: number; mb: number }
export function whisperPlan(c: Caps, b: Bench | null = bench.value): WhisperPlan {
  const s = settings.value, device = s.device === 'wasm' || !c.webgpu ? 'wasm' : 'webgpu';
  const auto = device === 'webgpu' ? 1 : b?.whisper_x && b.whisper_x > 6 ? 1 : 0, model = MODELS.find(m => m.id === s.model) ?? MODELS[auto]!;
  // Safari vor 26 verträgt die Asyncify-Variante nicht; ohne WebGPU ist sie auch unnötig.
  return { model, device, dtype: device === 'webgpu' ? { encoder_model: 'fp32', decoder_model_merged: 'q4' } : 'q8', asyncify: c.webgpu, threads: c.sab ? Math.min(4, Math.max(1, c.cores - 2)) : 1, mb: device === 'webgpu' ? model.gpu : model.wasm };
}
export type Route = 'webcodecs' | 'recorder' | 'ffmpeg';
export function renderRoute(c: Caps, videoDecodable = true): Route | null {
  if (c.h264_encode && c.video_decoder && c.offscreen && videoDecodable) return 'webcodecs';
  if (c.recorder && 'captureStream' in HTMLCanvasElement.prototype) return 'recorder';
  return typeof WebAssembly !== 'undefined' ? 'ffmpeg' : null;
}
export const routeLabel: Record<Route, string> = { webcodecs: 'Schnell (Video-Chip)', recorder: 'In Echtzeit (Aufnahme)', ffmpeg: 'Langsam (Notweg)' };
/** Geschätzte Sekunden für `sec` Sekunden Video. */
export function estimate(kind: 'analyse' | 'render', sec: number, c: Caps, b: Bench | null = bench.value): number {
  if (kind === 'render') { const r = renderRoute(c); return r === 'webcodecs' ? sec / (b?.render_x ?? 1.5) + 4 : r === 'recorder' ? sec + 5 : sec * 40; }
  const p = whisperPlan(c, b), rel = [1, 0.55, 0.2][MODELS.indexOf(p.model)]!, base = [1, 0.55, 0.2][Math.max(0, MODELS.findIndex(m => m.id === b?.whisper_model))]!;
  const x = b?.whisper_x ? b.whisper_x * rel / base : (p.device === 'webgpu' ? 14 : 3) * rel; return sec / x + sec / (b?.audio_x ?? 60) + (settings.value.cool_down ? sec / x * 0.08 : 0);
}
let lock: any = null, want = 0;
const acquire = async () => { try { if (want && !lock && document.visibilityState === 'visible') { lock = await (navigator as any).wakeLock?.request('screen'); lock?.addEventListener('release', () => { lock = null; }); } } catch { /* z. B. Stromsparmodus */ } };
document.addEventListener('visibilitychange', acquire);
/** Bildschirm anlassen, solange gearbeitet wird. */
export async function awake<T>(f: () => Promise<T>): Promise<T> { want++; void acquire(); try { return await f(); } finally { if (--want === 0) { await lock?.release().catch(() => {}); lock = null; } } }
