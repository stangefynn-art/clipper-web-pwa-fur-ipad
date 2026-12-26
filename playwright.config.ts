import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
  testDir: 'tests/e2e', timeout: 120_000, expect: { timeout: 15_000 }, fullyParallel: true, workers: 4, retries: process.env.CI ? 1 : 0, reporter: process.env.CI ? [['github'], ['list']] : 'list',
  use: { baseURL: 'http://localhost:4173', serviceWorkers: 'block', locale: 'de-DE', actionTimeout: 15_000 },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'], viewport: { width: 1180, height: 820 }, hasTouch: true } },
    { name: 'webkit-ipad', use: { ...devices['iPad Pro 11 landscape'] } },
    { name: 'webkit-iphone', use: { ...devices['iPhone 15'] }, testMatch: /(ui|library)\.spec/ },
  ],
  webServer: { command: 'npx vite preview --port 4173 --strictPort', url: 'http://localhost:4173', reuseExistingServer: true },
});
