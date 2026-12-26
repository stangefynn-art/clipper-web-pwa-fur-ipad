import { render } from 'preact';
import './ui/styles.css';
import { App } from './ui/app';
import { loadSettings, ready, settings } from './data/db';
import { detect, loadBench } from './media/capabilities';
import { effect } from '@preact/signals';

async function sw() {
  if (!('serviceWorker' in navigator) || !import.meta.env.PROD) return;
  try {
    const had = !!navigator.serviceWorker.controller, r = await navigator.serviceWorker.register('./sw.js');
    const watch = (w: ServiceWorker | null) => w?.addEventListener('statechange', () => { if (w.state === 'installed' && navigator.serviceWorker.controller) (window as any).__update?.(w); });
    if (r.waiting && had) (window as any).__update?.(r.waiting); r.addEventListener('updatefound', () => watch(r.installing)); await navigator.serviceWorker.ready;
    // Einmal neu laden, damit die Sicherheits-Header (für mehrere Rechenkerne) gelten. Nur ganz am Anfang.
    if (!had && !crossOriginIsolated && !sessionStorage.getItem('iso') && location.hash.length < 3) { sessionStorage.setItem('iso', '1'); if (!navigator.serviceWorker.controller) await new Promise<void>(res => { navigator.serviceWorker.addEventListener('controllerchange', () => res(), { once: true }); setTimeout(res, 2000); }); location.reload(); }
  } catch (e) { console.warn('Offline-Betrieb nicht verfügbar', e); }
}
(async () => {
  const root = document.getElementById('app')!;
  try { await loadSettings(); await ready('videos', 'clips', 'renders', 'campaigns', 'accounts', 'queue', 'posted', 'performance', 'examples', 'folders', 'music'); } catch (e: any) { root.textContent = String(e.message ?? e); return; }
  effect(() => { const t = settings.value.theme; if (t === 'auto') document.documentElement.removeAttribute('data-theme'); else document.documentElement.dataset.theme = t; });
  render(<App />, root); void detect(); void loadBench(); void sw(); void navigator.storage?.persist?.().catch(() => {});
})();
