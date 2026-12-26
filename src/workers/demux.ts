import { ALL_FORMATS, AdtsOutputFormat, AudioSampleSink, BlobSource, BufferTarget, EncodedAudioPacketSource, EncodedPacketSink, Input, Mp3OutputFormat, Mp4OutputFormat, OggOutputFormat, Output, WavOutputFormat, type InputAudioTrack, type OutputFormat } from 'mediabunny';
/** Zuletzt benutzte Datei bleibt offen, damit das Inhaltsverzeichnis großer Videos nur einmal gelesen wird. */
let cur: { key: string; input: Input } | null = null;
export function openInput(f: Blob): Input {
  const k = `${(f as File).name}|${f.size}|${(f as File).lastModified}`; if (cur?.key === k) return cur.input;
  cur?.input.dispose(); cur = { key: k, input: new Input({ source: new BlobSource(f, { maxCacheSize: 16 * 2 ** 20 }), formats: ALL_FORMATS }) }; return cur.input;
}
export async function audioTrack(f: Blob, i: number): Promise<InputAudioTrack | null> { return (await openInput(f).getAudioTracks())[i] ?? null; }
export const nativeAudio = async (t: InputAudioTrack) => { try { return await t.canDecode(); } catch { return false; } };

/** Dekodiert [start,end) als Float32 je Kanal (max. 2). Lücken werden mit Stille gefüllt, damit Zeiten stimmen. */
export async function decodeRange(t: InputAudioTrack, start: number, end: number, signal?: AbortSignal): Promise<{ rate: number; ch: Float32Array[] }> {
  const rate = await t.getSampleRate(), nc = Math.min(2, await t.getNumberOfChannels()), n = Math.max(1, Math.round((end - start) * rate)), ch = Array.from({ length: nc }, () => new Float32Array(n));
  for await (const s of new AudioSampleSink(t).samples(start, end)) {
    if (signal?.aborted) { s.close(); throw new DOMException('Abgebrochen', 'AbortError'); }
    const at = Math.round((s.timestamp - start) * rate), tmp = new Float32Array(s.numberOfFrames);
    for (let c = 0; c < nc; c++) { s.copyTo(tmp, { planeIndex: c, format: 'f32-planar' }); const a = Math.max(0, -at), b = Math.min(tmp.length, n - at); if (b > a) ch[c]!.set(tmp.subarray(a, b), at + a); }
    s.close();
  }
  return { rate, ch };
}
/** Schneidet die Original-Pakete aus (ohne neu zu kodieren), damit `decodeAudioData` sie lesen kann. */
export async function encodedSlice(t: InputAudioTrack, start: number, end: number): Promise<{ bytes: ArrayBuffer; first: number; codec: string; rate: number } | null> {
  const codec = await t.getCodec(), cfg = await t.getDecoderConfig(); if (!codec || !cfg) return null;
  const fmt: OutputFormat = codec === 'aac' ? new AdtsOutputFormat() : codec === 'mp3' ? new Mp3OutputFormat() : codec === 'opus' || codec === 'vorbis' ? new OggOutputFormat() : codec.startsWith('pcm') ? new WavOutputFormat() : new Mp4OutputFormat();
  if (!fmt.getSupportedAudioCodecs().includes(codec)) return null;
  const sink = new EncodedPacketSink(t), target = new BufferTarget(), out = new Output({ format: fmt, target }), src = new EncodedAudioPacketSource(codec); out.addAudioTrack(src); await out.start();
  let p = await sink.getPacket(Math.max(0, start - 0.1)) ?? await sink.getFirstPacket(), first = -1, meta: EncodedAudioChunkMetadata | undefined = { decoderConfig: cfg };
  while (p && p.timestamp < end + 0.05) { if (first < 0) first = p.timestamp; await src.add(p.clone({ timestamp: p.timestamp - first }), meta); meta = undefined; p = await sink.getNextPacket(p); }
  if (first < 0) { await out.cancel(); return null; }
  await out.finalize(); return { bytes: target.buffer!, first, codec, rate: await t.getSampleRate() };
}
