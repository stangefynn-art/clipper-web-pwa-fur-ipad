import { expect, test } from '@playwright/test';
import { hf, start, watch } from './helpers';
test('Selbsttest prüft das Gerät und misst das Tempo', async ({ page, context, browserName }) => {
  const err = watch(page); await hf(context); await start(page, '#/selbsttest'); await expect(page.getByText('Was dein Gerät kann')).toBeVisible();
  await page.getByRole('button', { name: 'Tempo testen' }).click(); await page.getByRole('button', { name: /MB laden/ }).click();
  await expect(page.getByText(/1 Stunde Stream untersuchen dauert etwa/)).toBeVisible({ timeout: 100_000 });
  const t = await page.locator('pre').textContent(); console.log(browserName + '\n' + t!.split('Rohdaten')[0]);
  expect(t).toMatch(/Video lesen: \d/); expect(t).toMatch(/Ton lesen: \d/); expect(t).toMatch(/Sprache erkennen: \d/); expect(t).toMatch(/Video erstellen: \d/); expect(err).toEqual([]);
});
