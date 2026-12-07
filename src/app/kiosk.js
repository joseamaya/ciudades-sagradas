// Modo museo (?kiosk=1 o ?modo=kiosco): pantalla completa y vuelta al atlas tras 90 s sin uso.
export function setupKiosk() {
  const params = new URLSearchParams(window.location.search);
  const kiosk = params.get('kiosk') === '1' || params.get('modo') === 'kiosco';
  if (!kiosk) return;

  document.body.classList.add('kiosk');
  const enterFullscreen = () => {
    document.documentElement.requestFullscreen?.().catch(() => {});
    window.removeEventListener('pointerdown', enterFullscreen);
  };
  window.addEventListener('pointerdown', enterFullscreen, { once: true });

  let idleTimer;
  const resetIdle = () => {
    clearTimeout(idleTimer);
    idleTimer = setTimeout(() => {
      if (window.location.hash && window.location.hash !== '#/') {
        window.location.hash = '#/';
      }
    }, 90000);
  };
  ['pointerdown', 'keydown', 'touchstart'].forEach((eventName) => {
    window.addEventListener(eventName, resetIdle, { passive: true });
  });
  resetIdle();
}
