import { toast } from '../ui/feedback.js';

// Informe QA (?debug=1 / ?qa=1): últimos errores de la página y métricas del visor.
const MAX_ISSUES = 20;
const issues = [];

export function recordQaIssue(type, details = {}) {
  issues.push({ type, time: new Date().toISOString(), ...details });
  if (issues.length > MAX_ISSUES) issues.shift();
}

export function trackPageErrors(getCity) {
  window.addEventListener('error', (event) => {
    recordQaIssue('error', {
      message: event.message || 'Error de ventana',
      source: event.filename || null,
      line: event.lineno || null,
      column: event.colno || null,
      city: getCity()?.id ?? null,
      route: window.location.hash || '#/',
    });
  });

  window.addEventListener('unhandledrejection', (event) => {
    recordQaIssue('unhandledrejection', {
      message: String(event.reason?.message ?? event.reason ?? 'Promesa rechazada'),
      city: getCity()?.id ?? null,
      route: window.location.hash || '#/',
    });
  });
}

export function buildQaReport(city, viewer) {
  return {
    schemaVersion: 1,
    generatedAt: new Date().toISOString(),
    route: window.location.hash || '#/',
    city: city?.id ?? null,
    cityName: city?.name ?? null,
    metrics: viewer?.getMetrics?.() ?? null,
    environment: viewer?.getEnvironment?.() ?? null,
    issues: [...issues],
  };
}

export function setupDebug(getViewer, buildReport) {
  const debugEl = document.createElement('div');
  debugEl.className = 'debug-panel';
  debugEl.innerHTML = '<button type="button" class="debug-copy" title="Incluye GPU, WebGL, PWA, flags y métricas">Copiar informe QA</button><pre class="debug-text" aria-live="polite"></pre>';
  document.body.appendChild(debugEl);
  const textEl = debugEl.querySelector('.debug-text');
  const copyButton = debugEl.querySelector('.debug-copy');

  const render = () => {
    const viewer = getViewer();
    const metrics = viewer?.getMetrics?.();
    if (!metrics) {
      textEl.textContent = 'debug · esperando visor 3D';
      return;
    }
    const environment = viewer?.getEnvironment?.();
    const mb = metrics.modelBytes ? `${(metrics.modelBytes / 1024 / 1024).toFixed(1)} MB` : '—';
    const gpu = environment?.webgl?.renderer || environment?.webgl?.vendor || '—';
    textEl.textContent = [
      `LOD ${metrics.lod ?? '—'} · ${metrics.lowPower ? 'móvil' : 'escritorio'} · ${metrics.timeOfDay}`,
      `${metrics.modelTriangles.toLocaleString('es')} tris · ${metrics.calls} calls · ${metrics.rendering ? `${metrics.fps || 0} fps · ${metrics.frameMs || 0} ms` : `reposo · ${metrics.fps || 0} fps`} · ${metrics.framesRendered ?? 0} frames`,
      `${metrics.viewport.width}×${metrics.viewport.height} @${metrics.pixelRatio} · sombras ${metrics.shadowMapSize[0]} · texturas ${metrics.textures} (${metrics.textureMB} MB)`,
      `GPU ${gpu} · WebGL ${environment?.webgl?.version ?? '—'} · máx. textura ${environment?.webgl?.maxTextureSize ?? '—'}`,
      `PWA ${environment?.standalone ? 'instalada' : 'navegador'} · SW ${environment?.serviceWorker ? 'sí' : 'no'} · ${environment?.online ? 'online' : 'offline'}`,
      `carga ${metrics.loadMs ?? '—'} ms · ${mb} · ${metrics.modelUrl ?? ''}`,
    ].join('\n');
  };

  copyButton.addEventListener('click', async () => {
    const report = buildReport();
    if (!report.metrics) {
      toast('El visor aún no está listo');
      return;
    }
    const text = JSON.stringify(report, null, 2);
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      document.execCommand('copy');
      area.remove();
    }
    toast('Informe QA copiado');
  });

  render();
  const debugTimer = setInterval(render, 500);
  window.addEventListener('beforeunload', () => clearInterval(debugTimer), { once: true });
}
