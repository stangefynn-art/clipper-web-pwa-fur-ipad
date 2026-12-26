import { media } from './remotes';
import { ffPcm } from './ffmpeg';
let ctx: OfflineAudioContext | null = null;
/** Ton-Zeitversatz: AAC-Dekoder lassen je nach Browser den Vorlauf weg. */
function skew(codec: string, packets: number, decoded: number): number { if (codec !== 'aac') return 0; const miss = packets - decoded; return miss >= 900 && miss <= 3200 ? miss : 0; }
export type PcmRoute = 'webcodecs' | 'decodeAudioData' | 'ffmpeg';
export let lastRoute: PcmRoute | null = null;
/** Holt [start,end) als PCM. Reihenfolge: AudioDecoder → decodeAudioData → ffmpeg.wasm */
export async function getPcm(file: File, track: number, start: number, end: number, o: { rate: number; mono?: boolean; signal?: AbortSignal; force?: PcmRoute }): Promise<Float32Array[]> {
  const n = Math.round((end - start) * o.rate), pad = (ch: Float32Array[]) => ch.map(c => { if (c.length === n) return c; const x = new Float32Array(n); x.set(c.subarray(0, n)); return x; });
  if (o.force !== 'ffmpeg') {
    const r = await media.call('pcm', { file, track, start, end, rate: o.rate, mono: !!o.mono }, { signal: o.signal }).catch(e => { if (e.name === 'AbortError') throw e; console.warn('Ton lesen', e); return { unsupported: true } as any; });
    if (r.none) return []; if (r.ch) { lastRoute = 'webcodecs'; return pad(r.ch); }
    if (r.encoded) try {
      ctx ??= new OfflineAudioContext(2, 48000, 48000); const { bytes, first, codec, rate } = r.encoded, frames = codec === 'aac' ? adtsFrames(new Uint8Array(bytes)) * 1024 : 0, b = await ctx.decodeAudioData(bytes);
      const miss = skew(codec, Math.round(frames * b.sampleRate / rate), b.length), t0 = first + miss / b.sampleRate, ch = Array.from({ length: Math.min(2, b.numberOfChannels) }, (_, c) => b.getChannelData(c)), a = Math.round((start - t0) * b.sampleRate), m = Math.round((end - start) * b.sampleRate);
      const cut = ch.map(c => { const x = new Float32Array(m); const s = Math.max(0, a), d = Math.max(0, -a); x.set(c.subarray(s, Math.max(s, Math.min(c.length, s + m - d))), d); return x; }); lastRoute = 'decodeAudioData';
      return pad(b.sampleRate === o.rate && !(o.mono && cut.length > 1) ? cut : await media.call('resample', { ch: cut, from: b.sampleRate, to: o.rate, mono: !!o.mono }));
    } catch (e) { console.warn('decodeAudioData', e); }
  }
  lastRoute = 'ffmpeg'; return pad(await ffPcm(file, track, start, end, o.rate, !!o.mono));
}
function adtsFrames(b: Uint8Array): number { let n = 0; for (let i = 0; i + 7 < b.length && b[i] === 0xff && (b[i + 1]! & 0xf0) === 0xf0; n++) i += ((b[i + 3]! & 3) << 11) | (b[i + 4]! << 3) | (b[i + 5]! >> 5); return n; }
/** Ganze Musik- oder Effektdatei dekodieren (kurz, darf in den Speicher). */
export async function decodeWhole(f: Blob, rate = 48000): Promise<Float32Array[]> {
  const c = new OfflineAudioContext(2, rate, rate); try { const b = await c.decodeAudioData(await f.arrayBuffer()); return Array.from({ length: Math.min(2, b.numberOfChannels) }, (_, i) => b.getChannelData(i).slice()); } catch { throw new Error('Diese Tondatei kann der Browser nicht lesen. Bitte MP3, M4A oder WAV verwenden.'); }
}
