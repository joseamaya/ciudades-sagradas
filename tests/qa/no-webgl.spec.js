import { test, expect } from '@playwright/test';
import { CATALOG_COUNT, expectNoConsoleErrors, openCity, trackConsole } from './helpers.js';

// Simula un navegador sin WebGL (desactivado, bloqueado o sin GPU compatible).
async function disableWebgl(page) {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function getContext(type, ...args) {
      if (/^(webgl2?|experimental-webgl)$/.test(type)) return null;
      return original.call(this, type, ...args);
    };
  });
}

test('sin WebGL: explica el motivo, conserva la ficha y no ensucia la consola', async ({ page }) => {
  await disableWebgl(page);
  const errors = trackConsole(page);
  await openCity(page, 'caral', { debug: false, qa: false });

  const error = page.locator('.city-error');
  await expect(error).toBeVisible();
  await expect(error.locator('.city-error__title')).toHaveText('Caral necesita WebGL 2');
  await expect(error).toContainText('WebGL 2 está desactivado o no es compatible');
  await expect(error.locator('button')).toHaveCount(0);
  await expect(error.locator('a')).toHaveAttribute('href', '#/');
  await expect(page.locator('#loading')).toBeHidden();
  await expect(page.locator('#city-canvas canvas')).toHaveCount(0);
  await expect(page.locator('.city-heading h1')).toHaveText('Caral');
  await expect(page.locator('[data-tour]')).toHaveCount(6);

  await error.locator('a').click();
  await expect(page.locator('.city-card')).toHaveCount(CATALOG_COUNT);
  expectNoConsoleErrors(errors);
});
