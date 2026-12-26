import { FFmpeg } from '@ffmpeg/ffmpeg';
import { asset } from './remotes';
/** Notweg für exotische Formate. Lädt 35 MB aus dem eigenen Projekt, nicht aus dem Netz. */
let ff: FFmpeg | null = null, mounted: File | null = null, tail: string[] = [];
export async function ffmpeg(): Promise<FFmpeg> {
  if (ff?.loaded) return ff; ff = new FFmpeg(); ff.on('log', ({ message }: any) => { tail.push(message); if (tail.length > 60) tail.shift(); });
  await ff.load({ coreURL: asset('vendor/ffmpeg/ffmpeg-core.js'), wasmURL: asset('vendor/ffmpeg/ffmpeg-core.wasm') }); return ff;
}
export function stopFfmpeg(): void { ff?.terminate(); ff = null; mounted = null; }
/** Bindet die Datei ein, ohne sie in den Speicher zu kopieren. */
export async function mountInput(file: File): Promise<string> {
  const f = await ffmpeg(); const path = '/in/' + file.name; if (mounted === file) return path; if (mounted) await f.unmount('/in'); else await f.createDir('/in').catch(() => {});
  await f.mount('WORKERFS' as any, { files: [file] }, '/in'); mounted = file; return path;
}
export async function exec(args: string[], onTime?: (sec: number) => void): Promise<void> {
  const f = await ffmpeg(); tail = []; const cb = ({ message }: any) => { const m = message.match(/time=(\d+):(\d+):([\d.]+)/); if (m) onTime?.(+m[1] * 3600 + +m[2] * 60 + +m[3]); }; f.on('log', cb);
  try { const c = await f.exec(['-hide_banner', '-nostdin', '-y', ...args]); if (c !== 0) { console.warn(tail.join('\n')); throw new Error('Diese Datei konnte auch der Notweg nicht verarbeiten: ' + (tail.filter(l => /error|invalid|unknown|not found/i.test(l)).at(-1) ?? 'unbekannter Fehler')); } } finally { f.off('log', cb); }
}
export async function ffPcm(file: File, track: number, start: number, end: number, rate: number, mono: boolean): Promise<Float32Array[]> {
  const f = await ffmpeg(), p = await mountInput(file); await exec(['-ss', String(start), '-t', String(end - start), '-i', p, '-map', `0:a:${track}`, '-vn', '-ac', mono ? '1' : '2', '-ar', String(rate), '-f', 'f32le', '/o.raw']);
  const d = await f.readFile('/o.raw') as Uint8Array; await f.deleteFile('/o.raw'); const x = new Float32Array(d.slice().buffer, 0, d.byteLength >> 2); if (mono) return [x];
  const n = x.length >> 1, a = new Float32Array(n), b = new Float32Array(n); for (let i = 0; i < n; i++) { a[i] = x[2 * i]!; b[i] = x[2 * i + 1]!; } return [a, b];
}
export async function ffProbe(file: File): Promise<{ duration: number; width: number; height: number; fps: number; video: string | null; audio: string | null; tracks: number }> {
  const f = await ffmpeg(), p = await mountInput(file), log: string[] = [], cb = ({ message }: any) => log.push(message); f.on('log', cb); await f.exec(['-hide_banner', '-i', p]); f.off('log', cb); const t = log.join('\n');
  const d = t.match(/Duration: (\d+):(\d+):([\d.]+)/), v = t.match(/Video: (\w+)[^\n]*?(\d{2,5})x(\d{2,5})/), fps = t.match(/([\d.]+) fps/), a = [...t.matchAll(/Audio: (\w+)/g)];
  if (!d || (!v && !a.length)) throw new Error('Dieses Format kann die App nicht lesen. Bitte das Video als MP4 speichern.'); return { duration: +d[1]! * 3600 + +d[2]! * 60 + +d[3]!, width: +(v?.[2] ?? 0), height: +(v?.[3] ?? 0), fps: +(fps?.[1] ?? 30), video: v?.[1] ?? null, audio: a[0]?.[1] ?? null, tracks: a.length };
}
