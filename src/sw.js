/* Service Worker: macht die App offline nutzbar und ergänzt die Sicherheits-Header,
   die GitHub Pages nicht setzen kann (nötig für SharedArrayBuffer). */
const VERSION = '__VERSION__';
const APP = 'clipper-app-' + VERSION;
const VENDOR = 'clipper-vendor-__VENDOR__';
const FILES = __FILES__;
const root = new URL('./', self.location).href;

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(APP);
  await Promise.all(FILES.map(async f => {
    const r = await fetch(root + f, { cache: 'reload' });
    if (!r.ok) throw new Error('Laden fehlgeschlagen: ' + f);
    await c.put(root + f, r);
  }));
  // Erststart sofort aktiv; Aktualisierungen warten, bis die Seite es erlaubt (kein Abbruch laufender Arbeit).
  if (!self.registration.active) await self.skipWaiting();
})()));
self.addEventListener('message', e => { if (e.data === 'skipWaiting') self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('clipper-') && k !== APP && k !== VENDOR) await caches.delete(k);
  await self.clients.claim();
})()));

function isolated(r) {
  if (!r || r.status === 0) return r;
  const h = new Headers(r.headers);
  h.set('Cross-Origin-Opener-Policy', 'same-origin');
  h.set('Cross-Origin-Embedder-Policy', 'require-corp');
  h.set('Cross-Origin-Resource-Policy', 'same-origin');
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || !req.url.startsWith(root)) return; // fremde Adressen (KI-Modelle) unverändert
  const url = req.url.split(/[?#]/)[0];
  e.respondWith((async () => {
    const key = url === root ? root + 'index.html' : url;
    const hit = await caches.match(key);
    if (hit) return isolated(hit);
    const r = await fetch(req);
    if (r.ok && r.status === 200 && (url.startsWith(root + 'vendor/') || url.endsWith('.wasm'))) {
      const c = await caches.open(VENDOR);
      try { await c.put(key, r.clone()); } catch { /* Speicher voll: läuft trotzdem weiter */ }
    }
    return isolated(r);
  })());
});
