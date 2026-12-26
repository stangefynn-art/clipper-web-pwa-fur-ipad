import { asset, media } from './remotes';
import { smoothTrack, type TrackPoint } from '../core/layout';
let det: any = null, failed = false;
async function detector(): Promise<any> {
  if (det || failed) return det;
  try { const { FaceDetector, FilesetResolver } = await import('@mediapipe/tasks-vision'); const fs = { wasmLoaderPath: asset('vendor/mediapipe/vision_wasm_internal.js'), wasmBinaryPath: asset('vendor/mediapipe/vision_wasm_internal.wasm') }; void FilesetResolver; det = await FaceDetector.createFromOptions(fs as any, { baseOptions: { modelAssetPath: asset('models/blaze_face_short_range.tflite'), delegate: 'CPU' }, runningMode: 'IMAGE', minDetectionConfidence: 0.5 }); } catch (e) { console.warn('Gesichtserkennung nicht verfügbar', e); failed = true; }
  return det;
}
export interface Face { x: number; y: number; w: number; h: number; score: number }
export async function facesIn(img: ImageBitmap): Promise<Face[]> { const d = await detector(); if (!d) return []; return d.detect(img).detections.map((q: any) => ({ x: q.boundingBox.originX / img.width, y: q.boundingBox.originY / img.height, w: q.boundingBox.width / img.width, h: q.boundingBox.height / img.height, score: q.categories[0]?.score ?? 0 })); }
/** Verfolgt das größte Gesicht (2 Bilder pro Sekunde). Leeres Ergebnis = fester Ausschnitt in der Mitte. */
export async function trackFace(file: File, parts: { s: number; e: number }[], signal?: AbortSignal): Promise<TrackPoint[]> {
  if (!(await detector())) return []; const ts: number[] = []; for (const p of parts) for (let t = p.s; t < p.e; t += 0.5) ts.push(t); ts.sort((a, b) => a - b); const pts: TrackPoint[] = [];
  for (let i = 0; i < ts.length; i += 20) { const b = await media.call<(ImageBitmap | null)[]>('stills', { file, times: ts.slice(i, i + 20), width: 480 }, { signal }); for (let k = 0; k < b.length; k++) { const im = b[k]; if (!im) continue; const f = (await facesIn(im)).sort((x, y) => y.w * y.h - x.w * x.h)[0]; if (f) pts.push({ t: ts[i + k]!, x: f.x + f.w / 2 }); im.close(); await new Promise(r => setTimeout(r)); } }
  return pts.length >= ts.length * 0.3 ? smoothTrack(pts) : [];
}
/** Schlägt den Kamera-Bereich vor: Gesicht finden und großzügig umranden. */
export async function suggestFacecam(img: ImageBitmap): Promise<{ x: number; y: number; w: number; h: number } | null> {
  const f = (await facesIn(img)).sort((a, b) => b.w * b.h - a.w * a.h)[0]; if (!f) return null; const w = Math.min(1, f.w * 3), h = Math.min(1, f.h * 2.4), x = Math.min(1 - w, Math.max(0, f.x + f.w / 2 - w / 2)), y = Math.min(1 - h, Math.max(0, f.y + f.h / 2 - h * 0.45)); return { x, y, w, h };
}
