import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// self-healing: #loginBtn эвдэрсний дараа AI (ChatGPT) санал болгосон локатор (prompts/ajil3.md)
test(`self-healing локатор (AI санал) — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const loginButton = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(loginButton).toBeVisible();
  await loginButton.click();
});

// семантик локатор: id/class-аас биш, элементийн үүрэг (role) ба харагдах нэрээр олно
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
