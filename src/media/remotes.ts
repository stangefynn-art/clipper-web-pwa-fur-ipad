import { Remote } from './rpc';
export const media = new Remote(() => new Worker(new URL('../workers/media.worker.ts', import.meta.url), { type: 'module' }));
export const whisper = new Remote(() => new Worker(new URL('../workers/whisper.worker.ts', import.meta.url), { type: 'module' }));
export const render = new Remote(() => new Worker(new URL('../workers/render.worker.ts', import.meta.url), { type: 'module' }));
export const llm = new Remote(() => new Worker(new URL('../workers/llm.worker.ts', import.meta.url), { type: 'module' }));
/** Absolute Adresse mitgelieferter Dateien (funktioniert auch unter /repo-name/). */
export const asset = (p: string) => new URL(p, document.baseURI.split('#')[0]).href;
