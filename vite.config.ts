import { defineConfig, type Plugin } from 'vite';
import preact from '@preact/preset-vite';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

/** Schreibt nach dem Bau den Service Worker mit der genauen Dateiliste. */
function serviceWorker(): Plugin {
  let out = 'dist';
  return {
    name: 'clipper-sw', apply: 'build',
    configResolved(c) { out = c.build.outDir; },
    closeBundle() {
      const files: string[] = [];
      const walk = (d: string) => { for (const f of readdirSync(d)) { const p = join(d, f); statSync(p).isDirectory() ? walk(p) : files.push(relative(out, p).replaceAll('\\', '/')); } };
      // Vite legt die ONNX-Laufzeit doppelt ab; benutzt wird nur die Kopie unter vendor/ort.
      for (const f of readdirSync(join(out, 'assets'))) if (/^ort-wasm.*\.wasm$/.test(f)) rmSync(join(out, 'assets', f));
      walk(out);
      const lock = createHash('sha1').update(readFileSync('package-lock.json')).digest('hex').slice(0, 8);
      // Große Teile (KI-Laufzeiten) werden erst bei Gebrauch gespeichert.
      const pre = files.filter(f => f !== 'sw.js' && !f.startsWith('vendor/') && !f.endsWith('.map') && !f.endsWith('.wasm') && f !== '.nojekyll');
      const h = createHash('sha1'); for (const f of pre) h.update(f).update(readFileSync(join(out, f)));
      const src = readFileSync('src/sw.js', 'utf8').replace('__VERSION__', h.digest('hex').slice(0, 10)).replace('__VENDOR__', lock).replace('__FILES__', JSON.stringify(pre));
      writeFileSync(join(out, 'sw.js'), src); writeFileSync(join(out, '.nojekyll'), '');
    },
  };
}
export default defineConfig({
  base: './',
  plugins: [preact(), serviceWorker()],
  define: { __APP_VERSION__: JSON.stringify(JSON.parse(readFileSync('package.json', 'utf8')).version) },
  build: { target: 'safari16.4', chunkSizeWarningLimit: 3000 },
  worker: { format: 'es' },
  optimizeDeps: { exclude: ['@ffmpeg/ffmpeg', '@huggingface/transformers'] },
  test: { include: ['tests/unit/**/*.test.ts'], environment: 'node' },
} as any);
