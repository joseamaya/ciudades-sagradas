// Estado recuperable cuando el visor no arranca: modelo caído o navegador sin WebGL 2.
export function showViewerError(refs, city, { webgl = true, onRetry } = {}) {
  const host = refs.canvas?.closest('.city-view');
  if (!host) return;
  host.querySelector('.city-error')?.remove();

  const box = document.createElement('div');
  box.className = 'city-error';
  box.setAttribute('role', 'alert');

  const title = document.createElement('p');
  title.className = 'city-error__title';
  title.textContent = webgl ? `No se pudo cargar ${city.name}` : `${city.name} necesita WebGL 2`;

  const detail = document.createElement('p');
  detail.textContent = webgl
    ? 'El modelo 3D no está disponible. Puedes reintentar o volver al atlas.'
    : 'Este navegador no puede mostrar el modelo 3D: WebGL 2 está desactivado o no es compatible. Actívalo o prueba con otro navegador; la ficha y el recorrido siguen disponibles.';

  const actions = document.createElement('div');
  actions.className = 'city-error__actions';

  const retry = document.createElement('button');
  retry.type = 'button';
  retry.textContent = 'Reintentar';
  retry.addEventListener('click', () => {
    retry.disabled = true;
    onRetry?.();
  });

  const back = document.createElement('a');
  back.href = '#/';
  back.textContent = 'Volver al atlas';

  if (webgl) actions.append(retry);
  actions.append(back);
  box.append(title, detail, actions);
  host.appendChild(box);
}
