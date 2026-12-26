import { env, pipeline, type AutomaticSpeechRecognitionPipeline } from '@huggingface/transformers';
import * as ort from 'onnxruntime-web/webgpu';
import { serve } from '../media/rpc';
import { energyVad, smoothRegions, type Region } from '../core/signals';
import type { Word } from '../core/types';
import { spreadWords } from '../core/srt';

let pipe: AutomaticSpeechRecognitionPipeline | null = null, loadedKey = '', vad: ort.InferenceSession | null = null, vadFailed = false, segmentOnly = false;
export function setupOrt(base: string, asyncify: boolean, threads: number) {
  const v = asyncify ? '.asyncify' : '', p = { mjs: `${base}vendor/ort/ort-wasm-simd-threaded${v}.mjs`, wasm: `${base}vendor/ort/ort-wasm-simd-threaded${v}.wasm` };
  for (const w of [env.backends.onnx.wasm, ort.env.wasm] as any[]) if (w) { w.wasmPaths = p; w.numThreads = threads; w.proxy = false; }
  env.allowLocalModels = false; env.useBrowserCache = true;
}
serve({
  async load({ base, model, device, asyncify, threads, dtype }, { progress }) {
    const key = [model, device, JSON.stringify(dtype)].join('|'); if (pipe && key === loadedKey) return true;
    setupOrt(base, asyncify, threads); await (pipe as any)?.dispose?.(); pipe = null; segmentOnly = false;
    const files = new Map<string, [number, number]>();
    pipe = await pipeline('automatic-speech-recognition', model, { device, dtype, progress_callback: (p: any) => { if (p.status === 'progress' && p.total) { files.set(p.file, [p.loaded, p.total]); let a = 0, b = 0; for (const [l, t] of files.values()) { a += l; b += t; } progress({ loaded: a, total: b }); } } }) as AutomaticSpeechRecognitionPipeline;
    loadedKey = key; return true;
  },
  /** Findet Sprache. Silero-Modell, sonst Energie. */
  async vad({ base, pcm, asyncify, threads }: { base: string; pcm: Float32Array; asyncify: boolean; threads: number }): Promise<{ regions: Region[]; method: string }> {
    if (!vad && !vadFailed) try { setupOrt(base, asyncify, threads); vad = await ort.InferenceSession.create(`${base}models/silero_vad_v5.onnx`, { executionProviders: ['wasm'] }); } catch (e) { console.warn('VAD-Modell nicht verfügbar', e); vadFailed = true; }
    if (!vad) return { regions: energyVad(pcm, 16000), method: 'energie' };
    const N = 512, C = 64, on: boolean[] = [], sr = new ort.Tensor('int64', BigInt64Array.from([16000n]), []); let state: ort.Tensor = new ort.Tensor('float32', new Float32Array(256), [2, 1, 128]), talking = false; const buf = new Float32Array(N + C);
    for (let i = 0; i + N <= pcm.length; i += N) { buf.copyWithin(0, N); buf.set(pcm.subarray(i, i + N), C); const r = await vad.run({ input: new ort.Tensor('float32', buf.slice(), [1, N + C]), state, sr }); state = r.stateN!; const p = (r.output!.data as Float32Array)[0]!; talking = p > (talking ? 0.3 : 0.45); on.push(talking); }
    return { regions: smoothRegions(on, N / 16000), method: 'silero' };
  },
  async transcribe({ pcm, offset, language }: { pcm: Float32Array; offset: number; language: string }): Promise<{ words: Word[]; exact: boolean; language?: string }> {
    if (!pipe) throw new Error('Das Sprachmodell ist nicht geladen.'); const dur = pcm.length / 16000, opt: any = { language: language === 'auto' ? undefined : language, task: 'transcribe', max_new_tokens: Math.min(440, 40 + Math.round(dur * 14)) };
    if (/\.en/.test(loadedKey)) { delete opt.language; delete opt.task; }
    if (!segmentOnly) try { const r: any = await pipe(pcm, { ...opt, return_timestamps: 'word' }); return { words: (r.chunks ?? []).map((c: any) => ({ w: String(c.text).trim(), s: offset + (c.timestamp[0] ?? 0), e: offset + Math.min(dur, c.timestamp[1] ?? dur) })).filter((w: Word) => w.w), exact: true }; } catch (e: any) { if (!/attention|alignment|timestamp/i.test(String(e?.message))) throw e; segmentOnly = true; }
    const r: any = await pipe(pcm, { ...opt, return_timestamps: true }); return { words: (r.chunks ?? []).flatMap((c: any) => spreadWords(String(c.text), offset + (c.timestamp[0] ?? 0), offset + Math.min(dur, c.timestamp[1] ?? dur))), exact: false };
  },
});
