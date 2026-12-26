import { expect, test } from '@playwright/test';
import { hf, pick, start, toReview, watch, withSrt } from './helpers';

test('Ganzer Weg: Video → Sprache zu Text (echtes Whisper) → Daten', async ({ page, context }) => {
  const err = watch(page); await hf(context); await start(page); await pick(page);
  await expect(page.getByText(/47 Sek.*MB/)).toBeVisible();
  await page.getByRole('button', { name: 'Untersuchen starten' }).click(); await page.getByRole('button', { name: /MB laden/ }).click();
  await expect(page).toHaveURL(/#\/suche\//, { timeout: 110_000 });
  const d = await page.evaluate(async () => { const db: IDBDatabase = await new Promise(r => { const q = indexedDB.open('clipper', 1); q.onsuccess = () => r(q.result); }); const g = (t: string) => new Promise<any[]>(r => { const q = db.transaction(t).objectStore(t).getAll(); q.onsuccess = () => r(q.result); }); return { t: (await g('transcripts'))[0], s: (await g('signals'))[0], v: (await g('videos'))[0] }; });
  const text = d.t.segments.map((s: any) => s.text).join(' '); console.log(text); expect(text.toLowerCase()).toMatch(/katze/); expect(d.v.analysis_done).toBe(true);
  const w = d.t.segments.flatMap((s: any) => s.words); expect(w.length).toBeGreaterThan(50); for (let i = 1; i < w.length; i++) expect(w[i].s).toBeGreaterThanOrEqual(w[i - 1].s); expect(w.at(-1).e).toBeLessThanOrEqual(47.5); expect(d.s.loudness_db.length).toBeGreaterThanOrEqual(46);
  expect(err).toEqual([]);
});
test('Brücke → Prüfen → Rendern → Qualität → Posten', async ({ page, browserName }) => {
  test.setTimeout(700_000); // WebKit rechnet hier ohne Video-Chip
  const err = watch(page); await start(page); await pick(page); await withSrt(page); await toReview(page);
  await expect(page.getByRole('heading', { name: 'Mein Chef hat meine Katze befördert' })).toBeVisible(); await page.keyboard.press('a'); await expect(page.getByText('Alles geprüft')).toBeVisible();
  await page.getByRole('button', { name: 'Videos erstellen' }).click(); await page.getByRole('button', { name: 'Alle erstellen' }).click();
  await expect(page.getByRole('button', { name: 'TikTok ✓' })).toBeVisible({ timeout: 400_000 }); await expect(page.getByRole('button', { name: 'Shorts ✓' })).toBeVisible({ timeout: 400_000 });
  const rs = await page.evaluate(async () => { const db: IDBDatabase = await new Promise(r => { const q = indexedDB.open('clipper', 1); q.onsuccess = () => r(q.result); }); return new Promise<any[]>(r => { const q = db.transaction('renders').objectStore('renders').getAll(); q.onsuccess = () => r(q.result.map((x: any) => ({ ...x, sheet: !!x.sheet }))); }); });
  console.log(browserName, rs.map(r => `${r.variant} ${r.route} ${r.width}x${r.height} ${r.duration.toFixed(2)}s ${(r.bytes / 1e6).toFixed(1)}MB ${r.qc.map((q: any) => q.key + '=' + q.level + (q.level === 'gut' ? '' : '(' + q.text + ')')).join(' ')}`).join('\n'));
  for (const r of rs) { expect(r.width).toBe(1080); expect(r.height).toBe(1920); expect(r.qc.filter((q: any) => q.level === 'fehler')).toEqual([]); expect(r.qc.find((q: any) => q.key === 'lautheit')).toMatchObject({ level: 'gut' }); /* fällt auch auf, wenn Tonpakete falsche Zeitstempel haben */ }
  await page.goto('/#/konten'); await page.getByRole('button', { name: 'Konto anlegen' }).last().click(); await page.getByLabel('Name', { exact: true }).fill('Haupt'); await page.getByLabel('Benutzername').fill('haupt'); await page.getByRole('button', { name: 'Speichern' }).click();
  await page.getByRole('button', { name: /hinzufügen$/ }).click(); await page.getByRole('button', { name: 'Nächsten Clip posten' }).click(); await expect(page.getByText('Jetzt in TikTok auf @haupt wechseln.')).toBeVisible(); await page.getByRole('button', { name: 'Gepostet' }).click();
  await expect(page.getByText('Protokoll (1)')).toBeVisible(); await page.getByRole('button', { name: /hinzufügen$/ }).click(); await expect(page.getByText(/wurde schon auf TikTok gepostet/)).toBeVisible();
  expect(err).toEqual([]);
});
