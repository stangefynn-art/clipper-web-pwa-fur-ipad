// Kopiert die WASM-Dateien aus node_modules in das Projekt, damit nichts von fremden CDNs geladen wird.
import { cpSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
const root = new URL('..', import.meta.url).pathname;
const out = join(root, 'public/vendor');
rmSync(out, { recursive: true, force: true });
const nm = join(root, 'node_modules');
// Transformers bringt evtl. eine eigene onnxruntime-web-Version mit: genau diese verwenden.
const tf = join(nm, '@huggingface/transformers');
const ort = existsSync(join(tf, 'node_modules/onnxruntime-web')) ? join(tf, 'node_modules/onnxruntime-web/dist') : join(nm, 'onnxruntime-web/dist');
const copy = (from, to) => { mkdirSync(dirname(join(out, to)), { recursive: true }); cpSync(from, join(out, to)); };
for (const v of ['', '.asyncify']) for (const e of ['mjs', 'wasm']) copy(join(ort, `ort-wasm-simd-threaded${v}.${e}`), `ort/ort-wasm-simd-threaded${v}.${e}`);
for (const e of ['js', 'wasm']) copy(join(nm, `@ffmpeg/core/dist/esm/ffmpeg-core.${e}`), `ffmpeg/ffmpeg-core.${e}`);
for (const f of ['vision_wasm_internal.js', 'vision_wasm_internal.wasm']) copy(join(nm, '@mediapipe/tasks-vision/wasm', f), `mediapipe/${f}`);
console.log('vendor ok');
