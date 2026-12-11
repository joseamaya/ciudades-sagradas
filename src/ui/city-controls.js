import { escapeAttr, escapeHtml, safeHttpsUrl } from './escape.js';
import { evidenceBadge } from './status.js';
import { toast } from './feedback.js';

function renderTourStop(refs, tour, tourIndex, sources) {
  const stop = tour[tourIndex];
  refs.tourCount.textContent = `${String(tourIndex + 1).padStart(2, '0')} / ${String(tour.length).padStart(2, '0')}`;
  refs.tourTitle.textContent = stop.title;
  refs.tourText.textContent = stop.text;
  if (refs.tourEvidence) refs.tourEvidence.innerHTML = evidenceBadge(stop.evidence, true);
  if (refs.tourSources) {
    const sourceById = new Map(sources.map((source) => [source.id, source]));
    const links = (stop.sourceIds || [])
      .map((id) => sourceById.get(id))
      .filter(Boolean)
      .map((source) => {
        const url = safeHttpsUrl(source.url);
        return url
          ? `<a href="${escapeAttr(url)}" target="_blank" rel="noreferrer">${escapeHtml(source.label)}<span aria-hidden="true">↗</span></a>`
          : '';
      })
      .join('');
    refs.tourSources.innerHTML = links ? `<span class="tour-sources__label">Fuentes:</span>${links}` : '';
  }
  refs.tourList.querySelectorAll('button').forEach((button, i) => {
    const active = i === tourIndex;
    button.classList.toggle('is-active', active);
    button.setAttribute('aria-current', String(active));
  });
}

function handlesKeyboardShortcuts(target) {
  if (!(target instanceof Element)) return true;
  return !target.closest(
    'input, textarea, select, button, a[href], [contenteditable], [role="textbox"]',
  );
}

// Enlaza panel, recorrido, hora, capas, audio y teclado de una ficha. Devuelve
// la limpieza: todos los listeners cuelgan de un AbortController.
export function bindCity(refs, city, { getViewer, audio }) {
  const controller = new AbortController();
  const { signal } = controller;
  const panel = refs.panel;
  const infoToggle = refs.infoToggle;
  const mobileQuery = window.matchMedia('(max-width: 980px)');
  const isMobile = () => mobileQuery.matches;
  const isPanelOpen = () =>
    isMobile() ? panel.classList.contains('is-open') : !panel.classList.contains('is-collapsed');

  const syncTourBarSpace = () => {
    const height = refs.tourBar?.offsetHeight;
    if (height) {
      document.documentElement.style.setProperty('--tour-bar-space', `${height + 16}px`);
    }
  };
  const tourBarObserver =
    refs.tourBar && 'ResizeObserver' in window
      ? new ResizeObserver(syncTourBarSpace)
      : null;
  tourBarObserver?.observe(refs.tourBar);
  syncTourBarSpace();
  const cleanup = () => {
    controller.abort();
    tourBarObserver?.disconnect();
    document.documentElement.style.removeProperty('--tour-bar-space');
  };

  const tour = city.tour || [];
  let tourIndex = 0;
  const updateTour = (index, fly = false) => {
    if (!tour.length) return;
    tourIndex = (index + tour.length) % tour.length;
    renderTourStop(refs, tour, tourIndex, city.sources || []);
    const stop = tour[tourIndex];
    if (fly && stop.camera) getViewer()?.setCamera(stop.camera, false);
  };

  const syncPanel = () => {
    if (isMobile()) panel.classList.remove('is-collapsed');
    else panel.classList.remove('is-open');
    const open = isPanelOpen();
    infoToggle?.setAttribute('aria-expanded', String(open));
    panel.setAttribute('aria-hidden', String(!open));
    panel.inert = !open;
  };

  const openPanel = ({ focus = false } = {}) => {
    panel.classList.remove('is-collapsed');
    if (isMobile()) panel.classList.add('is-open');
    syncPanel();
    if (focus && isMobile()) refs.panelClose?.focus();
  };

  const closePanel = ({ focus = false } = {}) => {
    panel.classList.remove('is-open');
    if (!isMobile()) panel.classList.add('is-collapsed');
    syncPanel();
    if (focus) infoToggle?.focus();
  };

  infoToggle?.addEventListener('click', () => {
    if (isPanelOpen()) closePanel();
    else openPanel({ focus: true });
  }, { signal });
  refs.panelClose?.addEventListener('click', () => closePanel({ focus: true }), { signal });
  refs.canvas?.addEventListener('pointerdown', () => {
    if (isMobile() && isPanelOpen()) closePanel();
  }, { signal });

  const handleViewportChange = () => {
    syncPanel();
    syncTourBarSpace();
  };
  mobileQuery.addEventListener('change', handleViewportChange, { signal });
  syncPanel();
  syncTourBarSpace();

  refs.sound?.addEventListener('click', async () => {
    try {
      const enabled = await audio.toggle();
      refs.sound.setAttribute('aria-pressed', String(enabled));
      toast(enabled ? 'Audio ambiental activado' : 'Audio ambiental desactivado');
    } catch (error) {
      console.warn('Audio no disponible', error);
      toast('El audio no está disponible en este navegador');
    }
  }, { signal });

  refs.timeButtons?.forEach((button) => {
    button.addEventListener('click', () => {
      getViewer()?.setTimeOfDay(button.dataset.time);
      refs.timeButtons.forEach((item) => {
        const active = item === button;
        item.classList.toggle('is-active', active);
        item.setAttribute('aria-pressed', String(active));
      });
    }, { signal });
  });

  refs.layerInputs?.forEach((input) => {
    input.addEventListener('change', () => getViewer()?.setLayer(input.dataset.layer, input.checked), { signal });
  });

  refs.tourList?.addEventListener('click', (event) => {
    const button = event.target.closest('[data-tour]');
    if (!button) return;
    updateTour(Number(button.dataset.tour), true);
  }, { signal });

  refs.tourNext?.addEventListener('click', () => updateTour(tourIndex + 1, true), { signal });
  refs.tourPrev?.addEventListener('click', () => updateTour(tourIndex - 1, true), { signal });

  updateTour(0, false);

  const keyHandler = (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'Escape') {
      if (isPanelOpen()) {
        closePanel({ focus: true });
        return;
      }
      window.location.hash = '#/';
      return;
    }
    if (!handlesKeyboardShortcuts(event.target)) return;
    if (event.key === 'ArrowRight') {
      event.preventDefault();
      updateTour(tourIndex + 1, true);
      return;
    }
    if (event.key === 'ArrowLeft') {
      event.preventDefault();
      updateTour(tourIndex - 1, true);
      return;
    }
    if (event.key.toLowerCase() === 'h') document.body.classList.toggle('ui-hidden');
  };
  window.addEventListener('keydown', keyHandler, { signal });

  if (document.body.classList.contains('kiosk')) {
    const startAudio = async () => {
      const enabled = await audio.enable();
      refs.sound?.setAttribute('aria-pressed', String(enabled));
    };
    window.addEventListener('pointerdown', startAudio, { once: true, signal });
  }

  return cleanup;
}
