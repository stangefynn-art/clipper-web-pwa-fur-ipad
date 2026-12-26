import { env, pipeline, TextStreamer, type TextGenerationPipeline } from '@huggingface/transformers';
import { serve } from '../media/rpc';
let pipe: TextGenerationPipeline | null = null, name = '';
serve({
  async load({ base, model }, { progress }) {
    if (pipe && name === model) return true;
    const w = env.backends.onnx.wasm as any; w.wasmPaths = { mjs: `${base}vendor/ort/ort-wasm-simd-threaded.asyncify.mjs`, wasm: `${base}vendor/ort/ort-wasm-simd-threaded.asyncify.wasm` }; w.proxy = false; env.allowLocalModels = false;
    const f = new Map<string, [number, number]>();
    pipe = await pipeline('text-generation', model, { device: 'webgpu', dtype: 'q4f16', progress_callback: (p: any) => { if (p.status === 'progress' && p.total) { f.set(p.file, [p.loaded, p.total]); let a = 0, b = 0; for (const [l, t] of f.values()) { a += l; b += t; } progress({ loaded: a, total: b }); } } }) as TextGenerationPipeline; name = model; return true;
  },
  async ask({ prompt, temperature, maxTokens }, { progress }) {
    if (!pipe) throw new Error('Das Sprachmodell ist nicht geladen.'); let n = 0;
    const streamer = new TextStreamer(pipe.tokenizer, { skip_prompt: true, callback_function: () => { if (++n % 8 === 0) progress({ tokens: n }); } });
    const r: any = await pipe([{ role: 'user', content: prompt }] as any, { max_new_tokens: maxTokens, do_sample: temperature > 0, temperature: temperature || undefined, top_p: 0.9, repetition_penalty: 1.05, streamer, tokenizer_encode_kwargs: { enable_thinking: false } } as any);
    const g = r[0].generated_text; return typeof g === 'string' ? g : g.at(-1).content;
  },
});
