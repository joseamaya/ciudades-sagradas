import { MAP, NEIGHBOURS, PERU, project } from '../data/peru-map.js';
import { escapeAttr, escapeHtml, safeAccent, safeHeroPath } from './escape.js';
import { maturityLabel, siteTypeLabels, statusBadges, SITE_TYPE_LABELS } from './status.js';

const ZONES = [
  { id: 'costa', label: 'Costa' },
  { id: 'sierra', label: 'Sierra' },
  { id: 'ceja-de-selva', label: 'Ceja de selva' },
];

// Escala partida: los 3000 años antes de nuestra era ocupan el 36 % de la franja.
const TIME_MIN = -3000;
const TIME_MAX = 1600;
const TIME_SPLIT = 0.36;
const TIME_TICKS = [-3000, -2000, -1000, 1, 500, 1000, 1500];

// Etiquetas del mapa: desplazamiento (en unidades del SVG) para que no se pisen.
const LABEL_OFFSETS = {
  aspero: { dx: -12, dy: 24, anchor: 'end' },
  'chan-chan': { dx: -12, dy: -6, anchor: 'end' },
  'huacas-de-moche': { dx: 12, dy: 14, anchor: 'start' },
  narihuala: { dx: 0, dy: 26, anchor: 'middle' },
};

const NEIGHBOUR_LABELS = {
  ECU: ['Ecuador', 150, 60],
  COL: ['Colombia', 420, 40],
  BRA: ['Brasil', 520, 380],
  BOL: ['Bolivia', 540, 690],
  CHL: ['Chile', 520, 820],
};

function joinNames(names) {
  if (names.length <= 1) return names[0] || '';
  return `${names.slice(0, -1).join(', ')} y ${names.at(-1)}`;
}

function catalogNotice(cities) {
  const released = cities.filter((city) => city.maturity === 'released');
  const preview = cities.filter((city) => ['preview', 'blockout'].includes(city.maturity));
  const research = cities.filter((city) => city.maturity === 'research');
  const parts = ['Preview público.'];

  if (released.length) {
    const references = released
      .map((city) => `${city.name}${city.version ? ` ${city.version}` : ''}`)
      .join(' y ');
    parts.push(`${references} ${released.length === 1 ? 'es' : 'son'} la referencia;`);
  }
  if (preview.length) {
    parts.push(
      `${joinNames(preview.map((city) => city.name))} ${preview.length === 1 ? 'sigue' : 'siguen'} en revisión.`,
    );
  }
  if (research.length) {
    parts.push(
      `${joinNames(research.map((city) => city.name))} ${research.length === 1 ? 'es ficha documental' : 'son fichas documentales'}.`,
    );
  }
  parts.push(
    cities.some((city) => ['partial', 'pending'].includes(city.qa))
      ? 'La QA de hardware está en curso.'
      : 'La QA de hardware está documentada.',
  );
  return parts.join(' ');
}

function startYear(city) {
  return Number.isFinite(city.timeline?.start) ? city.timeline.start : -Infinity;
}

/** Orden cronológico por inicio y, a igualdad, por fin; sin fechas, al final en su orden original. */
export function sortChronologically(cities) {
  return cities
    .map((city, index) => ({ city, index }))
    .sort((a, b) => {
      const sa = startYear(a.city);
      const sb = startYear(b.city);
      if (sa !== sb) {
        if (!Number.isFinite(sa)) return 1;
        if (!Number.isFinite(sb)) return -1;
        return sa - sb;
      }
      const ea = a.city.timeline?.end ?? 0;
      const eb = b.city.timeline?.end ?? 0;
      return ea - eb || a.index - b.index;
    })
    .map(({ city }) => city);
}

/** Posición (0–1) de un año en la franja de tiempo de escala partida. */
export function timePosition(year) {
  const y = Math.min(TIME_MAX, Math.max(TIME_MIN, year));
  if (y <= 0) return (TIME_SPLIT * (y - TIME_MIN)) / -TIME_MIN;
  return TIME_SPLIT + ((1 - TIME_SPLIT) * y) / TIME_MAX;
}

function yearLabel(year) {
  if (year <= 0) return `${Math.abs(year).toLocaleString('es')} a. C.`;
  return year === 1 ? '1 d. C.' : `${year.toLocaleString('es')}`;
}

function pad(number) {
  return String(number).padStart(2, '0');
}

function renderCard(city, number) {
  const isAvailable = city.availability === 'available';
  const maturity = escapeHtml(maturityLabel(city));
  const accent = escapeAttr(safeAccent(city.accent));
  const thumb = safeHeroPath(city.thumb);
  const monogram = escapeHtml(city.monogram || String(city.name).slice(0, 1));
  const siteTypes = siteTypeLabels(city.siteTypes);
  const typeData = escapeAttr((city.siteTypes || []).join('|'));
  const media = thumb
    ? `<div class="city-card__media" style="background-image:url('${escapeAttr(thumb)}')"></div>`
    : `<div class="city-card__media city-card__media--empty" style="--accent:${accent}">
         <span>${monogram}</span>
         <small>Ficha documental</small>
       </div>`;
  return `
    <a class="city-card${isAvailable ? ' city-card--available' : ''}" href="#/ciudad/${escapeAttr(city.id)}"
       data-city="${escapeAttr(city.id)}" data-zone="${escapeAttr(city.zone || '')}" data-site-types="${typeData}" style="--accent:${accent}"
       aria-label="${escapeAttr(`${city.name}: ${city.subtitle}`)}">
      <div class="city-card__frame">
        ${media}
        <span class="city-card__number" aria-hidden="true">${pad(number)}</span>
      </div>
      <div class="city-card__body">
        <div class="city-card__kicker">
          <span>${escapeHtml(city.culture)}</span>
          <span class="badge ${isAvailable ? 'badge--live' : ''}">${maturity}</span>
        </div>
        <h2>${escapeHtml(city.name)}</h2>
        <p class="city-card__subtitle">${escapeHtml(city.subtitle)}</p>
        <p class="city-card__type">${escapeHtml(siteTypes.join(' · '))}</p>
        <p class="city-card__period">${escapeHtml(city.period)}</p>
        <p class="city-card__summary">${escapeHtml(city.summary)}</p>
        <div class="city-card__foot">
          <span class="city-card__region">${escapeHtml(city.region)}</span>
          <div class="city-card__status">${statusBadges(city)}</div>
        </div>
      </div>
    </a>`;
}

function renderTimeline(cities) {
  const rows = cities
    .filter((city) => Number.isFinite(city.timeline?.start))
    .map((city, i) => {
      const left = timePosition(city.timeline.start) * 100;
      const width = Math.max(0.8, (timePosition(city.timeline.end) - timePosition(city.timeline.start)) * 100);
      return `
        <a class="timeline__row" href="#/ciudad/${escapeAttr(city.id)}" tabindex="-1"
           data-city="${escapeAttr(city.id)}" data-zone="${escapeAttr(city.zone || '')}" data-site-types="${escapeAttr((city.siteTypes || []).join('|'))}"
           style="--accent:${escapeAttr(safeAccent(city.accent))}">
          <span class="timeline__label"><b>${pad(i + 1)}</b> ${escapeHtml(city.name)}</span>
          <span class="timeline__track">
            <span class="timeline__bar" style="left:${left.toFixed(2)}%;width:${width.toFixed(2)}%"></span>
          </span>
        </a>`;
    })
    .join('');
  const ticks = TIME_TICKS.map(
    (year) => `<span class="timeline__tick${year === 1 ? ' timeline__tick--era' : ''}${[-2000, -1000, 500].includes(year) ? ' timeline__tick--minor' : ''}" style="left:${(timePosition(year) * 100).toFixed(2)}%">${yearLabel(year)}</span>`,
  ).join('');
  return `
    <section class="timeline" aria-labelledby="timeline-title">
      <div class="timeline__head">
        <h2 id="timeline-title" class="eyebrow">Línea de tiempo</h2>
        <p>Escala partida: los milenios antes de nuestra era están comprimidos.</p>
      </div>
      <div class="timeline__rows" aria-hidden="true">${rows}</div>
      <div class="timeline__axis" aria-hidden="true"><span class="timeline__axis-pad"></span><span class="timeline__ticks">${ticks}</span></div>
    </section>`;
}

function renderMap(cities) {
  const neighbours = NEIGHBOURS.map(([code, d]) => `<path class="atlas-map__land" data-country="${code}" d="${d}"></path>`).join('');
  const labels = Object.values(NEIGHBOUR_LABELS)
    .map(([name, x, y]) => `<text class="atlas-map__country" x="${x}" y="${y}">${name}</text>`)
    .join('');
  const points = cities
    .filter((city) => Number.isFinite(city.coordinates?.lat) && Number.isFinite(city.coordinates?.lon))
    .map((city, i) => {
      const [x, y] = project(city.coordinates.lat, city.coordinates.lon);
      const o = LABEL_OFFSETS[city.id] || { dx: 12, dy: 6, anchor: 'start' };
      return `
        <a class="atlas-map__point" href="#/ciudad/${escapeAttr(city.id)}" tabindex="-1"
           data-city="${escapeAttr(city.id)}" data-zone="${escapeAttr(city.zone || '')}" data-site-types="${escapeAttr((city.siteTypes || []).join('|'))}"
           style="--accent:${escapeAttr(safeAccent(city.accent))}">
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="12" class="atlas-map__halo"></circle>
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.5" class="atlas-map__dot"></circle>
          <text x="${(x + o.dx).toFixed(1)}" y="${(y + o.dy).toFixed(1)}" text-anchor="${o.anchor}">
            <tspan class="atlas-map__num">${pad(i + 1)}</tspan> ${escapeHtml(city.name)}
          </text>
        </a>`;
    })
    .join('');
  return `
    <aside class="atlas-map" aria-labelledby="map-title">
      <h2 id="map-title" class="eyebrow">Mapa</h2>
      <svg viewBox="0 0 ${MAP.width} ${MAP.height}" role="img" aria-label="Mapa del Perú con la ubicación de los sitios del atlas">
        <g class="atlas-map__neighbours">${neighbours}</g>
        <path class="atlas-map__peru" d="${PERU}"></path>
        <text class="atlas-map__sea" x="40" y="640">Océano</text>
        <text class="atlas-map__sea" x="40" y="664">Pacífico</text>
        ${labels}
        <g aria-hidden="true">${points}</g>
      </svg>
      <p class="atlas-map__credit">Contornos: Natural Earth (dominio público).</p>
    </aside>`;
}

function bindInteractions(root) {
  const linked = (id) => root.querySelectorAll(`[data-city="${CSS.escape(id)}"]`);
  let hot = null;
  const setHot = (id) => {
    if (hot === id) return;
    if (hot) for (const el of linked(hot)) el.classList.remove('is-hot');
    hot = id;
    if (hot) for (const el of linked(hot)) el.classList.add('is-hot');
  };
  for (const el of root.querySelectorAll('[data-city]')) {
    el.addEventListener('pointerenter', () => setHot(el.dataset.city));
    el.addEventListener('pointerleave', () => setHot(null));
    el.addEventListener('focus', () => setHot(el.dataset.city));
    el.addEventListener('blur', () => setHot(null));
  }

  const buttons = root.querySelectorAll('.atlas-filters [data-zone]');
  const count = root.querySelector('.atlas-filters__count');
  const typeFilter = root.querySelector('[data-site-type-filter]');
  let selectedZone = '';
  const updateFilters = () => {
    const selectedType = typeFilter?.value || '';
    let visible = 0;
    for (const el of root.querySelectorAll('.city-card, .timeline__row, .atlas-map__point')) {
      const zoneMatch = !selectedZone || el.dataset.zone === selectedZone;
      const types = (el.dataset.siteTypes || '').split('|').filter(Boolean);
      const typeMatch = !selectedType || types.includes(selectedType);
      const match = zoneMatch && typeMatch;
      if (el.classList.contains('city-card')) {
        el.hidden = !match;
        if (match) visible += 1;
      } else {
        el.classList.toggle('is-dim', !match);
      }
    }
    if (count) count.textContent = `${visible} ${visible === 1 ? 'sitio' : 'sitios'}`;
  };
  for (const button of buttons) {
    button.addEventListener('click', () => {
      selectedZone = button.dataset.zone;
      for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
      updateFilters();
    });
  }
  typeFilter?.addEventListener('change', updateFilters);
}

export function renderCatalog(root, cities, { onPrefetch } = {}) {
  const ordered = sortChronologically(cities);
  const withModel = cities.filter((city) => city.availability === 'available').length;
  const oldestYears = Math.max(
    0,
    ...cities.map((city) => (Number.isFinite(city.yearsAgo) ? city.yearsAgo : 0)),
  );
  const cards = ordered.map((city, i) => renderCard(city, i + 1)).join('');

  const stats = [
    `<span><strong>${cities.length}</strong> sitios</span>`,
    `<span><strong>${withModel}</strong> con modelo 3D</span>`,
    oldestYears
      ? `<span><strong>${oldestYears.toLocaleString('es')}</strong> años</span>`
      : '',
  ]
    .filter(Boolean)
    .join('');

  const zones = ZONES.filter((zone) => cities.some((city) => city.zone === zone.id));
  const siteTypes = [...new Set(cities.flatMap((city) => city.siteTypes || []))]
    .sort((a, b) => (SITE_TYPE_LABELS[a] || a).localeCompare(SITE_TYPE_LABELS[b] || b, 'es'));
  const filters = `
    <div class="atlas-filters" aria-label="Filtros del atlas">
      <div class="atlas-filters__group" role="group" aria-label="Filtrar por región natural">
        <button type="button" data-zone="" aria-pressed="true">Todas</button>
        ${zones.map((zone) => `<button type="button" data-zone="${zone.id}" aria-pressed="false">${zone.label}</button>`).join('')}
      </div>
      <label class="atlas-filters__type">Tipología
        <select data-site-type-filter>
          <option value="">Todos los tipos</option>
          ${siteTypes.map((type) => `<option value="${escapeAttr(type)}">${escapeHtml(SITE_TYPE_LABELS[type] || type)}</option>`).join('')}
        </select>
      </label>
      <span class="atlas-filters__count" aria-live="polite">${cities.length} sitios</span>
      <span class="atlas-filters__hint">Ordenadas de la más antigua a la más reciente</span>
    </div>`;

  root.innerHTML = `
    <section class="catalog">
      <header class="catalog__header">
        <div class="catalog__brand">
          <span class="eyebrow">Atlas del Perú antiguo</span>
          <h1>Ciudades<br /><em>Sagradas</em></h1>
        </div>
        <div class="catalog__intro">
          <p class="lede">Ciudades, santuarios y otros sitios del Perú antiguo, estudiados desde su arquitectura y sus fuentes.</p>
          <p>Un atlas para mirar de cerca la arquitectura, el paisaje y la memoria de sociedades que transformaron los Andes. Cada ficha distingue lo documentado de lo interpretado.</p>
          <div class="catalog__stats">${stats}</div>
          <p class="catalog__notice">${escapeHtml(catalogNotice(cities))}</p>
        </div>
      </header>

      ${renderTimeline(ordered)}
      ${filters}

      <div class="atlas-layout">
        <div class="city-grid">${cards}</div>
        ${renderMap(ordered)}
      </div>

      <footer class="catalog__footer">
        <p>Reconstrucciones artísticas basadas en fuentes arqueológicas públicas. No son fotografías históricas.</p>
        <p>Hecho para museos, aulas y curiosos. <span class="dot">·</span> Español</p>
      </footer>
    </section>`;

  bindInteractions(root);

  if (!onPrefetch) return;
  const prefetch = () => onPrefetch();
  for (const card of root.querySelectorAll('.city-card--available')) {
    card.addEventListener('pointerenter', prefetch, { once: true });
    card.addEventListener('focus', prefetch, { once: true });
    card.addEventListener('touchstart', prefetch, { once: true, passive: true });
  }
}
