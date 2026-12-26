// Erzeugt die App-Symbole (einmalig, Ergebnis liegt im Projekt).
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [n, s, pad] of [['icon-192', 192, 0], ['icon-512', 512, 0], ['icon-maskable-512', 512, 0.1], ['apple-touch-icon', 180, 0]]) {
    await p.setViewportSize({ width: s, height: s });
    const k = 100 * (1 - 2 * pad), o = 100 * pad;
    await p.setContent(`<style>*{margin:0}</style><svg width="${s}" height="${s}" viewBox="0 0 100 100"><defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#ff5a3c"/><stop offset="1" stop-color="#c2185b"/></linearGradient></defs><rect width="100" height="100" fill="url(#g)"/><g transform="translate(${o} ${o}) scale(${k / 100})"><rect x="31" y="16" width="38" height="68" rx="8" fill="#fff"/><path d="M43 37 L62 50 L43 63Z" fill="#d32f4f"/><path d="M14 34v32M86 34v32M22 42v16M78 42v16" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".85"/></g></svg>`);
    await p.screenshot({ path: `public/icons/${n}.png` });
  }
  await b.close();
})();
