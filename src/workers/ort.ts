import { env } from '@huggingface/transformers';
import * as ort from 'onnxruntime-web/webgpu';
/** Startet die KI-Laufzeit. Installierte Apps auf dem iPad lehnten das Nachladen der .mjs-Datei ab
    („Importing a module script failed“). Darum gilt die fest eingebaute Fassung (kann WebGPU, ein Rechenkern).
    Nur ohne Grafikchip wird die Fassung für mehrere Kerne nachgeladen, und nur, wenn das nachweislich klappt. */
let done: Promise<void> | null = null;
export const setupOrt = (base: string, device: 'webgpu' | 'wasm', threads: number) => done ??= (async () => {
  const dir = `${base}vendor/ort/ort-wasm-simd-threaded`, set = (paths: any, n: number) => { for (const w of [env.backends.onnx.wasm, ort.env.wasm] as any[]) if (w) { w.wasmPaths = paths; w.numThreads = n; w.proxy = false; } };
  env.allowLocalModels = false; env.useBrowserCache = true;
  env.useWasmCache = false; // sonst lädt transformers.js die Datei über eine Blob-Adresse
  set({ wasm: `${dir}.asyncify.wasm` }, 1);
  if (device === 'wasm') try { await import(/* @vite-ignore */ `${dir}.mjs`); set({ mjs: `${dir}.mjs`, wasm: `${dir}.wasm` }, threads); } catch (e) { console.warn('Mehrere Rechenkerne nicht möglich, nehme die eingebaute Fassung', e); }
  try { const c = await caches.open('transformers-cache'); for (const k of await c.keys()) if (k.url.startsWith(`${base}vendor/`)) await c.delete(k); } catch { /* alte Kopien, unwichtig */ }
})();
