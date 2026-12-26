import { CanvasSink, type InputVideoTrack } from 'mediabunny';
import { serve, Transfer } from '../media/rpc';
import { audioTrack, decodeRange, encodedSlice, nativeAudio, openInput } from './demux';
import { detectBeats, loudness, peaks, resample, toMono } from '../core/dsp';
import { buildClipAudio } from './clipaudio';
import { edgeSilence, isDark } from '../core/qc';
import { round } from '../core/time';

const vtrack = async (f: Blob): Promise<InputVideoTrack | null> => openInput(f).getPrimaryVideoTrack();
serve({
  async probe({ file }: { file: File }) {
    const inp = openInput(file); if (!(await inp.canRead())) throw new Error('Dieses Dateiformat kann die App nicht direkt lesen.');
    const v = await inp.getPrimaryVideoTrack(), as = await inp.getAudioTracks(), duration = await inp.getDurationFromMetadata().catch(() => null) ?? await inp.computeDuration();
    let fps = 30; if (v) try { fps = round((await v.computePacketStats(120)).averagePacketRate, 2); } catch { /* egal */ }
    return { duration, fps, video: v && { codec: await v.getCodec(), width: await v.getDisplayWidth(), height: await v.getDisplayHeight(), canDecode: await v.canDecode().catch(() => false), hdr: await v.hasHighDynamicRange().catch(() => false) }, audio: await Promise.all(as.map(async a => ({ codec: await a.getCodec(), rate: await a.getSampleRate(), channels: await a.getNumberOfChannels(), name: await a.getName(), native: await nativeAudio(a) }))) };
  },
  /** Ton als PCM – oder die Original-Pakete, falls der Browser hier keinen AudioDecoder hat. */
  async pcm({ file, track, start, end, rate, mono }, { signal }) {
    const t = await audioTrack(file, track); if (!t) return { none: true };
    if (!(await nativeAudio(t))) { const s = await encodedSlice(t, start, end); return s ? new Transfer({ encoded: s }, [s.bytes]) : { unsupported: true }; }
    const d = await decodeRange(t, start, end, signal), src = mono ? [toMono(d.ch)] : d.ch, ch = src.map(c => { const r = resample(c, d.rate, rate); return r === c && r.byteLength !== r.buffer.byteLength ? r.slice() : r; });
    return new Transfer({ ch }, [...new Set(ch.map(c => c.buffer as ArrayBuffer))]);
  },
  resample({ ch, from, to, mono }) { const src: Float32Array[] = mono ? [toMono(ch)] : ch, o = src.map(c => resample(c, from, to)); return new Transfer(o, [...new Set(o.map(c => c.buffer as ArrayBuffer))]); },
  async stills({ file, times, width }, { signal, progress }) {
    const v = await vtrack(file); if (!v) throw new Error('Kein Bild im Video'); const w = await v.getDisplayWidth(), h = await v.getDisplayHeight(), out: (ImageBitmap | null)[] = [], sink = new CanvasSink(v, { width, height: Math.round(width * h / w / 2) * 2, fit: 'fill' });
    for await (const c of sink.canvasesAtTimestamps(times)) { if (signal.aborted) break; out.push(c ? await createImageBitmap(c.canvas as OffscreenCanvas) : null); progress(out.length / times.length); }
    return new Transfer(out, out.filter(Boolean) as ImageBitmap[]);
  },
  /** Bildwechsel: vergleicht winzige Stichbilder (eins alle 2 Sekunden). */
  async scenes({ file, start, end }, { signal, progress }) {
    const v = await vtrack(file); if (!v) return []; const n = Math.ceil(end - start), out = Array(n).fill(0) as number[], ts: number[] = []; for (let t = start; t < end; t += 2) ts.push(t);
    let prev: Uint8ClampedArray | null = null, i = 0; for await (const c of new CanvasSink(v, { width: 32, height: 18, fit: 'fill' }).canvasesAtTimestamps(ts)) { if (signal.aborted) break; if (c) { const px = (c.canvas as OffscreenCanvas).getContext('2d')!.getImageData(0, 0, 32, 18).data; if (prev) { let d = 0; for (let k = 0; k < px.length; k++) d += Math.abs(px[k]! - prev[k]!); out[Math.min(n - 1, i * 2)] = round(Math.min(1, d / px.length / 60), 2); } prev = new Uint8ClampedArray(px); } if (++i % 20 === 0) progress(i / ts.length); }
    return out;
  },
  peaks({ ch, n }) { return peaks(toMono(ch), n); },
  beats({ ch, rate }) { return detectBeats(toMono(ch), rate); },
  clipAudio(arg) { const r = buildClipAudio(arg); return new Transfer(r, r.ch.map(c => c.buffer as ArrayBuffer)); },
  /** Untersucht ein fertiges Video wirklich (liest die Datei neu ein). Ton kommt als PCM von außen, falls nötig. */
  async inspect({ file, pcm }: { file: File; pcm: Float32Array[] | null }) {
    const inp = openInput(file), v = await vtrack(file), a = (await inp.getAudioTracks())[0] ?? null; if (!v) throw new Error('Das fertige Video enthält kein Bild.');
    const duration = await inp.computeDuration(), width = await v.getDisplayWidth(), height = await v.getDisplayHeight(), codec = await v.getCodecParameterString() ?? await v.getCodec() ?? '?';
    let ch = pcm, rate = 48000; if (!ch && a && await nativeAudio(a)) { const d = await decodeRange(a, 0, duration); ch = d.ch; rate = d.rate; }
    const sil = ch ? edgeSilence(toMono(ch), rate) : { start: 0, end: 0 }, lufs = ch ? loudness(ch, rate) : -Infinity;
    const cols = 4, rows = 2, sw = 180, sh = Math.round(sw * height / width), sheet = new OffscreenCanvas(cols * sw, rows * sh), sc = sheet.getContext('2d')!; let dark: boolean[] = [];
    if (await v.canDecode()) { const ts = [0.05, ...Array.from({ length: 6 }, (_, i) => duration * (i + 1) / 7), Math.max(0, duration - 0.15)]; let i = 0;
      for await (const c of new CanvasSink(v, { width: sw, height: sh, fit: 'fill' }).canvasesAtTimestamps(ts)) { if (c) { const g = (c.canvas as OffscreenCanvas).getContext('2d')!; dark[i] = isDark(g.getImageData(0, 0, sw, sh).data); sc.drawImage(c.canvas as OffscreenCanvas, (i % cols) * sw, Math.floor(i / cols) * sh); } i++; } }
    return { duration, width, height, codec, has_audio: !!a, needs_pcm: !!a && !ch, lufs, silent_start: sil.start, silent_end: sil.end, dark_start: !!dark[0], dark_end: !!dark[7], sheet: await sheet.convertToBlob({ type: 'image/jpeg', quality: 0.8 }) };
  },
});
