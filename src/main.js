import { AmbientAudio } from './core/audio.js';
import { hasWebgl2 } from './core/viewer-logic.js';
import { setupKiosk } from './app/kiosk.js';
import { registerServiceWorker, warmOfflineCache } from './app/pwa.js';
import { buildQaReport, setupDebug, trackPageErrors } from './app/qa.js';
import { parseRoute } from './app/router.js';
import { renderCatalog } from './ui/catalog.js';
import { renderCity } from './ui/city.js';
import { bindCity } from './ui/city-controls.js';
import { hideLoading, setLoading, showLoading, toast } from './ui/feedback.js';
import { showViewerError } from './ui/viewer-error.js';

const app = document.getElementById('app');

const PARAMS = new URLSearchParams(window.location.search);
const DEBUG = PARAMS.has('debug');
const QA = DEBUG || PARAMS.has('qa') || import.meta.env.DEV;
const audio = new AmbientAudio();
let cities = [];
let viewer = null;
let currentCity = null;
let cityBindings = null;
let routeToken = 0;

const asset = (path) => new URL(path, document.baseURI).href;
const cityContext = { getViewer: () => viewer, audio };
const qaReport = () => buildQaReport(currentCity, viewer);

let cityViewerPromise = null;
function loadCityViewer() {
  if (!cityViewerPromise) {
    cityViewerPromise = import('./core/viewer.js')
      .then(({ CityViewer }) => CityViewer)
      .catch((error) => {
        cityViewerPromise = null;
        throw error;
      });
  }
  return cityViewerPromise;
}

async function fetchJson(path) {
  const response = await fetch(asset(path), { cache: 'no-store' });
  if (!response.ok) throw new Error(`No se pudo cargar ${path} (${response.status})`);
  return response.json();
}

function disposeViewer() {
  if (!viewer) return;
  viewer.dispose();
  viewer = null;
}

function cleanupCityBindings() {
  cityBindings?.();
  cityBindings = null;
}

function goCatalog() {
  if (window.location.hash && window.location.hash !== '#/') {
    window.history.replaceState(null, '', '#/');
  }
  routeToken += 1;
  disposeViewer();
  audio.disable();
  currentCity = null;
  cleanupCityBindings();
  document.title = 'Ciudades Sagradas';
  renderCatalog(app, cities, {
    onPrefetch: () => {
      loadCityViewer().catch(() => {});
    },
  });
  hideLoading();
  window.scrollTo({ top: 0, behavior: 'instant' });
}

async function openCity(id) {
  const token = ++routeToken;
  cleanupCityBindings();
  const meta = cities.find((city) => city.id === id);
  if (!meta) {
    goCatalog();
    return;
  }

  disposeViewer();
  audio.disable();
  showLoading(`Preparando ${meta.name}…`);

  let city;
  try {
    city = await fetchJson(`cities/${id}/city.json`);
  } catch (error) {
    console.error(error);
    hideLoading();
    toast('No se pudo cargar la ficha de la ciudad.');
    goCatalog();
    return;
  }

  if (token !== routeToken) return;
  currentCity = city;
  document.title = `${city.name} · Ciudades Sagradas`;
  const refs = renderCity(app, city);

  if (!refs.available) {
    hideLoading();
    return;
  }

  if (!hasWebgl2()) {
    hideLoading();
    cityBindings = bindCity(refs, city, cityContext);
    showViewerError(refs, city, { webgl: false });
    return;
  }

  let instance = null;
  try {
    const CityViewer = await loadCityViewer();
    if (token !== routeToken) return;
    instance = new CityViewer(refs.canvas, {
      onProgress: (progress) => {
        if (token !== routeToken) return;
        setLoading(8 + progress * 90, `Cargando ${city.name}…`);
      },
      onReady: () => {
        if (token !== routeToken) return;
        setLoading(100, 'Listo');
        setTimeout(() => {
          if (token === routeToken) hideLoading();
        }, 260);
        warmOfflineCache();
      },
      onError: (error) => {
        if (token !== routeToken) return;
        console.error(error);
        hideLoading();
        toast('No se pudo cargar el modelo 3D.');
        showViewerError(refs, city, { onRetry: () => openCity(city.id) });
      },
    });
    viewer = instance;
    cityBindings = bindCity(refs, city, cityContext);
    await instance.load(city);
    if (token !== routeToken) {
      instance.dispose();
      if (viewer === instance) viewer = null;
    }
  } catch (error) {
    if (token !== routeToken) {
      instance?.dispose();
      if (viewer === instance) viewer = null;
      return;
    }
    console.error(error);
    hideLoading();
    toast('No se pudo iniciar el visor 3D.');
    showViewerError(refs, city, { onRetry: () => openCity(city.id) });
    if (instance) {
      instance.dispose();
      if (viewer === instance) viewer = null;
    }
  }
}

async function route() {
  const { section, id } = parseRoute(window.location.hash);
  if (section === 'ciudad' && id) {
    await openCity(id);
  } else {
    goCatalog();
  }
}

async function boot() {
  trackPageErrors(() => currentCity);
  if (DEBUG) setupDebug(() => viewer, qaReport);
  registerServiceWorker();
  setupKiosk();
  try {
    cities = await fetchJson('cities/index.json');
  } catch (error) {
    console.error(error);
    app.innerHTML = '<p style="padding:40px">No se pudo cargar el atlas. Revisa la conexión e inténtalo de nuevo.</p>';
    hideLoading();
    return;
  }
  window.addEventListener('hashchange', route);
  if (QA) {
    window.__ciudadesSagradas = {
      get cities() {
        return cities;
      },
      get viewer() {
        return viewer;
      },
      get city() {
        return currentCity;
      },
      metrics: () => viewer?.getMetrics?.() ?? null,
      qaReport,
      debug: DEBUG,
      openCity,
      goCatalog,
    };
  }
  await route();
}

boot();
