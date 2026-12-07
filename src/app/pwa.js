const NO_SW = new URLSearchParams(window.location.search).has('nosw');
const asset = (path) => new URL(path, document.baseURI).href;

// Tras cargar un modelo, guarda en la caché del service worker los recursos ya
// descargados para que la ciudad abra sin conexión.
export async function warmOfflineCache() {
  if (NO_SW || !import.meta.env.PROD || !('caches' in window) || !('serviceWorker' in navigator)) return;
  try {
    const ready = await Promise.race([
      navigator.serviceWorker.ready,
      new Promise((resolve) => setTimeout(() => resolve(null), 5000)),
    ]);
    if (!ready) return;
    const cacheName = (await caches.keys()).find((key) => key.startsWith('ciudades-sagradas-'));
    if (!cacheName) return;
    const cache = await caches.open(cacheName);
    const resources = performance
      .getEntriesByType('resource')
      .map((entry) => entry.name)
      .filter((url) => url.startsWith(window.location.origin));
    const urls = new Set([window.location.origin + window.location.pathname, ...resources]);
    await Promise.all(
      [...urls].map(async (url) => {
        if (await cache.match(url)) return;
        await cache.add(url).catch(() => {});
      }),
    );
  } catch (error) {
    console.warn('No se pudo preparar la caché offline', error);
  }
}

export function registerServiceWorker() {
  if (NO_SW || !import.meta.env.PROD || !('serviceWorker' in navigator)) return;
  window.addEventListener('load', () => {
    navigator.serviceWorker
      .register(asset('sw.js'))
      .then(() => warmOfflineCache())
      .catch((error) => {
        console.warn('Service worker no registrado', error);
      });
  });
}
