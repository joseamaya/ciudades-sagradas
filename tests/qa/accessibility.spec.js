import { test, expect } from '@playwright/test';
import { CATALOG_COUNT, expectNoConsoleErrors, hasWebgl, openCity, trackConsole, waitForViewer } from './helpers.js';

test('ficha: semántica del panel y controles con estado', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  const errors = trackConsole(page);
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  const canvas = page.locator('#city-canvas');
  await expect(canvas).toHaveAttribute('role', 'img');
  await expect(canvas).toHaveAttribute('aria-describedby', 'city-canvas-help');
  await expect(page.locator('#city-canvas-help')).toHaveClass(/sr-only/);

  const toggle = page.locator('#info-toggle');
  const panel = page.locator('#city-panel');
  const mobile = await page.evaluate(() => window.matchMedia('(max-width: 980px)').matches);
  await expect(toggle).toHaveAttribute('aria-controls', 'city-panel');
  await expect(toggle).toHaveAttribute('aria-expanded', String(!mobile));
  await expect(panel).toHaveAttribute('aria-hidden', String(mobile));
  if (mobile) await expect(panel).toHaveAttribute('inert', '');

  if (mobile) {
    await toggle.dispatchEvent('click');
    await expect(toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(panel).toHaveAttribute('aria-hidden', 'false');
  } else {
    await toggle.dispatchEvent('click');
    await expect(toggle).toHaveAttribute('aria-expanded', 'false');
    await expect(panel).toHaveAttribute('inert', '');
    await expect(panel).toHaveAttribute('aria-hidden', 'true');
    await toggle.dispatchEvent('click');
    await expect(toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(panel).not.toHaveAttribute('inert', '');
  }

  await expect(page.locator('[data-time="morning"]')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('[data-tour="0"]')).toHaveAttribute('aria-current', 'true');
  await page.locator('[data-time="night"]').dispatchEvent('click');
  await expect(page.locator('[data-time="night"]')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('[data-time="morning"]')).toHaveAttribute('aria-pressed', 'false');

  expectNoConsoleErrors(errors);
});

test('movimiento reducido: sin amortiguación ni vuelo animado', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);
  const state = await page.evaluate(() => {
    const viewer = window.__ciudadesSagradas?.viewer;
    return {
      reducedMotion: viewer?.reducedMotion,
      damping: viewer?.controls?.enableDamping,
    };
  });
  expect(state.reducedMotion).toBe(true);
  expect(state.damping).toBe(false);
});

test('teclado: modificadores y controles no cambian de parada', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  const mobile = await page.evaluate(() => window.matchMedia('(max-width: 980px)').matches);
  if (mobile) await page.locator('#info-toggle').click();

  const title = page.locator('#tour-title');
  const before = await title.textContent();

  await page.evaluate(() => {
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', altKey: true }));
  });
  await expect(title).toHaveText(before);

  await page.locator('[data-layer]').first().focus();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowLeft');
  await expect(title).toHaveText(before);

  await page.keyboard.press('Control+h');
  await expect(page.locator('body')).not.toHaveClass(/ui-hidden/);

  await page.evaluate(() => document.activeElement?.blur());
  await page.keyboard.press('h');
  await expect(page.locator('body')).toHaveClass(/ui-hidden/);
});

test('teclado: Escape cierra la ficha antes de salir', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  if (await page.evaluate(() => window.matchMedia('(max-width: 980px)').matches)) {
    await page.locator('#info-toggle').click();
  }
  await expect(page.locator('#info-toggle')).toHaveAttribute('aria-expanded', 'true');

  await page.keyboard.press('Escape');
  await expect(page.locator('#info-toggle')).toHaveAttribute('aria-expanded', 'false');
  await page.keyboard.press('Escape');
  await expect(page).toHaveURL(/#\/?$/);
});

test('recorrido: texto completo legible a 375 px', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await page.setViewportSize({ width: 375, height: 812 });
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  const state = await page.locator('#tour-text').evaluate((element) => {
    const style = getComputedStyle(element);
    return {
      clamp: style.webkitLineClamp,
      scrollHeight: element.scrollHeight,
      clientHeight: element.clientHeight,
      text: element.textContent,
    };
  });
  const expected = await page.evaluate(
    () => window.__ciudadesSagradas?.city?.tour?.[0]?.text ?? '',
  );

  expect(state.clamp === 'none' || state.clamp === '').toBe(true);
  expect(state.text).toBe(expected);
  expect(state.text.length).toBeGreaterThan(140);
  expect(state.scrollHeight).toBeLessThanOrEqual(state.clientHeight + 1);

  await page.locator('#info-toggle').click();
  await expect(page.locator('#info-toggle')).toHaveAttribute('aria-expanded', 'true');
  const overlap = await page.evaluate(() => {
    const panel = document.getElementById('city-panel').getBoundingClientRect();
    const bar = document.getElementById('tour-bar').getBoundingClientRect();
    return panel.bottom - bar.top;
  });
  expect(overlap).toBeLessThanOrEqual(1);
});

test('panel: sigue visible tras cerrar en escritorio y pasar a móvil', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await page.setViewportSize({ width: 1600, height: 900 });
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  await page.keyboard.press('Escape');
  await expect(page.locator('#info-toggle')).toHaveAttribute('aria-expanded', 'false');

  await page.setViewportSize({ width: 375, height: 812 });
  await page.locator('#info-toggle').click();
  await expect(page.locator('#info-toggle')).toHaveAttribute('aria-expanded', 'true');
  await expect(page.locator('#city-panel')).toHaveAttribute('aria-hidden', 'false');
  await expect
    .poll(async () =>
      page.locator('#city-panel').evaluate((element) => getComputedStyle(element).opacity),
    )
    .toBe('1');
});

test('navegación: ciudad disponible a otra y Escape vuelve al atlas', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  await page.evaluate(() => {
    window.location.hash = '#/ciudad/chan-chan';
  });
  await expect(page.locator('.city-heading h1')).toHaveText('Chan Chan');
  await expect(page).toHaveURL(/#\/ciudad\/chan-chan$/);
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page).toHaveURL(/#\/$/);
});

test('navegación: volver y reabrir no duplica el teclado', async ({ page }) => {
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  await openCity(page, 'caral', { lod: 1, debug: false });
  await waitForViewer(page);

  const cityCount = await page.evaluate(() => window.__ciudadesSagradas.cities.length);
  const tourCount = await page.evaluate(() => window.__ciudadesSagradas.city.tour.length);
  const paddedTourCount = String(tourCount).padStart(2, '0');

  for (let i = 0; i < 2; i += 1) {
    await page.locator('.back-link').click();
    await expect(page.locator('.city-card')).toHaveCount(cityCount);
    await page.locator('.city-card[href="#/ciudad/caral"]').click();
    await waitForViewer(page);
  }

  await expect(page.locator('#tour-count')).toHaveText(`01 / ${paddedTourCount}`);
  await page.evaluate(() => document.activeElement?.blur());
  await page.keyboard.press('ArrowRight');
  await expect(page.locator('#tour-count')).toHaveText(`02 / ${paddedTourCount}`);
});

test('fallo de ficha: vuelve al atlas con URL limpia', async ({ page }) => {
  await page.route('**/cities/caral/city.json', (route) => route.abort());
  await openCity(page, 'caral', { lod: 1, debug: false });
  await expect(page.locator('.city-card')).toHaveCount(CATALOG_COUNT);
  await expect(page).toHaveURL(/#\/$/);
});

test('fallo de modelo: muestra estado recuperable y reintenta', async ({ page }) => {
  test.slow();
  test.skip(!(await hasWebgl(page)), 'WebGL no disponible en este navegador headless');
  let fail = true;
  await page.route('**/cities/caral/*.glb', (route) => (fail ? route.abort() : route.continue()));
  await openCity(page, 'caral', { lod: 0, flags: ['nosw'], debug: false });
  await expect(page.locator('.city-error')).toBeVisible({ timeout: 60_000 });
  await expect(page.locator('.city-error__title')).toContainText('Caral');
  await expect(page.locator('.city-error button')).toHaveText('Reintentar');
  await expect(page.locator('.city-error a')).toHaveAttribute('href', '#/');

  fail = false;
  await page.locator('.city-error button').click();
  await waitForViewer(page);
  await expect(page.locator('.city-error')).toHaveCount(0);
});
