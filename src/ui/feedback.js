// Barra de carga y avisos breves (toast) compartidos por el atlas y la ficha.
let toastTimer = null;

const el = (id) => document.getElementById(id);

export function setLoading(progress, message) {
  const bar = el('loading-bar');
  const text = el('loading-text');
  if (bar) bar.style.width = `${Math.max(0, Math.min(100, progress))}%`;
  if (message && text) text.textContent = message;
}

export function showLoading(message) {
  const text = el('loading-text');
  if (text) text.textContent = message;
  setLoading(4);
  el('loading').hidden = false;
}

export function hideLoading() {
  el('loading').hidden = true;
}

export function toast(message) {
  const toastEl = el('toast');
  toastEl.textContent = message;
  toastEl.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.hidden = true;
  }, 2600);
}
