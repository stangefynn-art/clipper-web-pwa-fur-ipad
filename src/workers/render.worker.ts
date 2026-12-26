import { AudioSample, AudioSampleSource, BufferTarget, CanvasSource, Mp4OutputFormat, Output, StreamTarget, VideoSampleSink, canEncodeAudio, type StreamTargetChunk } from 'mediabunny';
import { registerAacEncoder } from '@mediabunny/aac-encoder';
import { serve } from '../media/rpc';
import { openInput } from './demux';
import { compose, srcTimeAt, union, type Plan } from '../core/compose';
import type { Box } from '../core/captions';
let aac: Promise<void> | null = null;
/** Fehlt der AAC-Encoder (iPadOS vor 26), übernimmt eine WASM-Variante. */
const ensureAac = () => aac ??= canEncodeAudio('aac', { numberOfChannels: 2, sampleRate: 48000, bitrate: 160000 }).catch(() => false).then(ok => { if (!ok) registerAacEncoder(); });
serve({
  async render({ file, plan, audio, rate, name }: { file: File; plan: Plan; audio: Float32Array[]; rate: number; name: string }, { progress, signal }) {
    await ensureAac(); const v = await openInput(file).getPrimaryVideoTrack(); if (!v) throw new Error('Das Video hat kein Bild.');
    let sync: any = null, buf: BufferTarget | null = null;
    try { const d = await navigator.storage.getDirectory(), h = await d.getFileHandle(name, { create: true }); sync = await (h as any).createSyncAccessHandle(); sync.truncate(0); } catch { sync = null; }
    const target = sync ? new StreamTarget(new WritableStream<StreamTargetChunk>({ write(c) { sync.write(c.data, { at: c.position }); } }), { chunked: true, chunkSize: 4 * 2 ** 20 }) : (buf = new BufferTarget());
    const cv = new OffscreenCanvas(plan.W, plan.H), ctx = cv.getContext('2d', { alpha: false })!, out = new Output({ format: new Mp4OutputFormat({ fastStart: sync ? false : 'in-memory' }), target }), vs = new CanvasSource(cv, { codec: 'avc', bitrate: plan.bitrate * 1e6, keyFrameInterval: 2, latencyMode: 'quality' }), as = audio.length ? new AudioSampleSource({ codec: 'aac', bitrate: 160000 }) : null;
    out.addVideoTrack(vs, { frameRate: plan.fps }); if (as) out.addAudioTrack(as);
    try {
      await out.start(); const frames = Math.max(1, Math.round(plan.edl.duration * plan.fps)), first = await v.getFirstTimestamp(); let box: Box | null = null, i = 0, aPos = 0; const block = 1024; // genau ein AAC-Paket: WebKit gibt sonst allen Paketen eines Blocks denselben Zeitstempel (Ton stottert)
      const pushAudio = async (until: number) => { while (as && aPos < audio[0]!.length && aPos / rate < until) { const n = Math.min(block, audio[0]!.length - aPos), d = new Float32Array(n * audio.length); audio.forEach((c, k) => d.set(c.subarray(aPos, aPos + n), k * n)); const s = new AudioSample({ data: d, format: 'f32-planar', numberOfChannels: audio.length, sampleRate: rate, timestamp: aPos / rate }); await as.add(s); s.close(); aPos += n; } };
      const times = function* () { for (let k = 0; k < frames; k++) yield Math.max(first, srcTimeAt(plan, (k + 0.5) / plan.fps)); };
      let have = false;
      for await (const s of new VideoSampleSink(v).samplesAtTimestamps(times())) {
        if (signal.aborted) { s?.close(); throw new DOMException('Abgebrochen', 'AbortError'); }
        const t = i / plan.fps; if (s) { const img = s.toCanvasImageSource(); box = union(box, compose(ctx, img, s.displayWidth, s.displayHeight, plan, t)); if ('close' in img) (img as VideoFrame).close(); s.close(); have = true; }
        else if (!have) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, plan.W, plan.H); }
        await vs.add(t, 1 / plan.fps); i++; if (i % 10 === 0) { progress(i / frames); await pushAudio(t + 1.5); }
      }
      await pushAudio(Infinity); await out.finalize(); sync?.flush(); sync?.close(); const bytes = buf ? new Blob([buf.buffer!], { type: 'video/mp4' }) : null; return { frames: i, box, blob: bytes, mime: 'video/mp4' };
    } catch (e) { await out.cancel().catch(() => {}); try { sync?.close(); } catch { /* schon zu */ } if (sync) await navigator.storage.getDirectory().then(d => d.removeEntry(name)).catch(() => {}); throw e; }
  },
});
