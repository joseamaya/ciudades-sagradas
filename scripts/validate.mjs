import { readFile, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { parseCsv } from './validate-lib.mjs';
import { inspectGlb } from './model-metrics.mjs';
import { checkCitySchema, checkIndexSchema } from './city-schema.mjs';

const root = process.cwd();
const errors = [];
const warnings = [];
const modelMetrics = [];

// Tipos, campos obligatorios y enumerados: schemas/city.schema.json y
// schemas/city-index.schema.json. Aquí quedan las reglas que cruzan archivos.
const REQUIRED_LAYERS = ['city', 'terrain', 'props', 'reference'];
const LEGACY_FALLBACKS = new Set(['cities/caral/model.glb']);
const requiredAssets = [];

async function readJson(file) {
  const full = path.join(root, file);
  if (!existsSync(full)) throw new Error(`Falta ${file}`);
  return JSON.parse(await readFile(full, 'utf8'));
}

function check(condition, message) {
  if (!condition) errors.push(message);
}

const index = await readJson('public/cities/index.json');
const indexErrors = checkIndexSchema(index);
errors.push(...indexErrors);
if (!Array.isArray(index)) {
  for (const error of errors) console.error(`ERROR  ${error}`);
  console.log('Validación: FALLÓ');
  process.exit(1);
}

const ids = new Set();
for (const entry of index) {
  if (entry.thumb != null) {
    check(
      String(entry.thumb).startsWith(`cities/${entry.id}/hero.`),
      `${entry.id}: thumb debe apuntar a cities/${entry.id}/hero.(jpg|jpeg|png|webp)`,
    );
  }
  check(!ids.has(entry.id), `id duplicado: ${entry.id}`);
  ids.add(entry.id);

  const cityPath = `public/cities/${entry.id}/city.json`;
  const city = await readJson(cityPath);
  const cityErrors = checkCitySchema(city, `${entry.id} (city.json)`);
  errors.push(...cityErrors);
  check(city.id === entry.id, `${entry.id}: city.json tiene id "${city.id}"`);

  for (const field of ['name', 'subtitle', 'culture', 'period', 'region', 'availability', 'maturity', 'evidence', 'qa']) {
    check(entry[field] === city[field], `${entry.id}: index.json y city.json difieren en "${field}"`);
  }
  check((entry.version ?? null) === (city.version ?? null), `${entry.id}: index.json y city.json difieren en "version"`);
  check(
    JSON.stringify(entry.siteTypes) === JSON.stringify(city.siteTypes),
    `${entry.id}: index.json y city.json difieren en "siteTypes"`,
  );
  check(
    entry.coordinates?.lat === city.coordinates?.lat && entry.coordinates?.lon === city.coordinates?.lon,
    `${entry.id}: index.json y city.json difieren en "coordinates"`,
  );
  check(!(entry.timeline?.start >= entry.timeline?.end), `${entry.id}: timeline.start debe ser anterior a timeline.end`);
  // Con la estructura rota, las comprobaciones de assets darían errores en cascada.
  if (cityErrors.length) continue;

  const sourceIds = new Set();
  for (const source of city.sources || []) {
    check(!sourceIds.has(source.id), `${entry.id}: id de fuente duplicado "${source.id}"`);
    sourceIds.add(source.id);
  }
  for (const [stopIndex, stop] of (city.tour || []).entries()) {
    for (const sourceId of stop.sourceIds || []) {
      check(sourceIds.has(sourceId), `${entry.id}: tour[${stopIndex}] referencia fuente inexistente "${sourceId}"`);
    }
  }

  const dossier = `docs/fuentes/${entry.id}.md`;
  check(existsSync(path.join(root, dossier)), `${entry.id}: falta el dossier ${dossier}`);
  check(existsSync(path.join(root, 'public', 'cities', entry.id, 'README.md')), `${entry.id}: falta public/cities/${entry.id}/README.md`);

  if (entry.thumb) {
    check(existsSync(path.join(root, 'public', entry.thumb)), `${entry.id}: falta la portada ${entry.thumb}`);
  }

  if (city.fog) {
    check(!(city.fog.near >= city.fog.far), `${entry.id}: fog.near debe ser menor que fog.far`);
  }

  if (city.availability === 'available') {
    check(
      !Number.isFinite(city.camera?.near) || !Number.isFinite(city.camera?.far) || city.camera.near < city.camera.far,
      `${entry.id}: camera.near debe ser menor que camera.far`,
    );
    check(
      !Number.isFinite(city.camera?.far) || !Number.isFinite(city.fog?.far) || city.camera.far >= city.fog.far,
      `${entry.id}: camera.far debe cubrir fog.far`,
    );

    const heroPath = path.join(root, 'public', 'cities', entry.id, 'hero.jpg');
    check(existsSync(heroPath), `${entry.id}: falta public/cities/${entry.id}/hero.jpg`);
    if (existsSync(heroPath)) {
      const heroBytes = (await stat(heroPath)).size;
      if (heroBytes > 400 * 1024) {
        warnings.push(`${entry.id}: hero.jpg de ${Math.round(heroBytes / 1024)} KB (objetivo < 400 KB)`);
      }
    }
    check(existsSync(path.join(root, 'docs', 'remaster', entry.id, 'cobertura.md')), `${entry.id}: falta docs/remaster/${entry.id}/cobertura.md`);

    const levels = city.lod?.levels ?? {};
    check(Boolean(levels['0']), `${entry.id}: falta LOD0 en lod.levels`);
    check(Boolean(levels['1']), `${entry.id}: falta LOD1 en lod.levels`);
    if (city.model && levels['0']) {
      check(city.model === levels['0'], `${entry.id}: city.model debe coincidir con lod.levels["0"]`);
    }
    if (city.lod?.default && city.lod.default !== 'auto') {
      check(Boolean(levels[city.lod.default]), `${entry.id}: lod.default "${city.lod.default}" no existe en levels`);
    }
    const layerIds = new Set();
    for (const layer of city.layers || []) {
      check(!layerIds.has(layer.id), `${entry.id}: capa duplicada "${layer.id}"`);
      layerIds.add(layer.id);
    }
    for (const required of REQUIRED_LAYERS) {
      check(layerIds.has(required), `${entry.id}: falta la capa estándar "${required}"`);
    }

    const modelPaths = [city.model, ...Object.values(levels), city.fallbackModel].filter(Boolean);
    const levelPaths = new Set(Object.values(levels));
    const strictModels = new Set([city.model, ...levelPaths].filter(Boolean));
    const actualLayers = new Set();
    for (const model of new Set(modelPaths)) {
      requiredAssets.push({ id: entry.id, asset: `public/${model}` });
      const modelPath = path.join(root, 'public', model);
      check(existsSync(modelPath), `${entry.id}: falta el modelo ${model}`);
      if (!existsSync(modelPath)) continue;
      const size = (await stat(modelPath)).size;
      const mb = size / (1024 * 1024);
      if (mb > 25) warnings.push(`${entry.id}: modelo ${model} de ${mb.toFixed(1)} MB (objetivo < 25 MB)`);
      let info;
      try {
        info = await inspectGlb(modelPath);
      } catch (error) {
        errors.push(`${entry.id}: ${model}: ${error.message}`);
        continue;
      }
      const level = Object.entries(levels).find(([, url]) => url === model)?.[0] ?? null;
      modelMetrics.push({ id: entry.id, model, level, triangles: info.triangles, bytes: size, images: info.images });
      if (strictModels.has(model)) {
        check(info.missingLayers.length === 0, `${entry.id}: ${model} tiene ${info.missingLayers.length} nodos con mesh sin extras.layer`);
        for (const layer of info.layers) {
          if (!layerIds.has(layer)) {
            errors.push(`${entry.id}: ${model} trae la capa "${layer}" no declarada en city.json`);
          }
          actualLayers.add(layer);
        }
        if (level === '0' && (info.triangles < 150000 || info.triangles > 250000)) {
          warnings.push(`${entry.id}: LOD0 ${info.triangles.toLocaleString('es')} tris fuera del rango 150.000–250.000`);
        }
        if (level === '1' && (info.triangles < 25000 || info.triangles > 80000)) {
          warnings.push(`${entry.id}: LOD1 ${info.triangles.toLocaleString('es')} tris fuera del rango 25.000–80.000`);
        }
        if (level === '0' && info.images > 40) {
          warnings.push(`${entry.id}: LOD0 tiene ${info.images} imágenes (objetivo ≤ 40)`);
        }
        if (level === '1' && info.images > 32) {
          warnings.push(`${entry.id}: LOD1 tiene ${info.images} imágenes (objetivo ≤ 32)`);
        }
      } else if (info.missingLayers.length) {
        if (LEGACY_FALLBACKS.has(model)) {
          warnings.push(`${entry.id}: fallback legado ${model} sin extras.layer; excepción documentada`);
        } else {
          errors.push(`${entry.id}: fallback ${model} tiene ${info.missingLayers.length} nodos con mesh sin extras.layer`);
        }
      }
    }
    requiredAssets.push({ id: entry.id, asset: `public/cities/${entry.id}/hero.jpg` });
    for (const layer of layerIds) {
      check(actualLayers.has(layer), `${entry.id}: la capa "${layer}" no aparece en ningún LOD`);
    }
    const levelImages = Object.fromEntries(
      modelMetrics
        .filter((metric) => metric.id === entry.id && metric.level != null)
        .map((metric) => [metric.level, metric.images]),
    );
    if (levelImages['0'] != null && levelImages['1'] != null) {
      check(
        levelImages['1'] <= levelImages['0'],
        `${entry.id}: LOD1 tiene ${levelImages['1']} imágenes y LOD0 ${levelImages['0']}; LOD1 no debe superar a LOD0`,
      );
    }
  }
}

check(existsSync(path.join(root, 'docs/fuentes/registro-assets.csv')), 'Falta docs/fuentes/registro-assets.csv');

const swTemplatePath = path.join(root, 'scripts/sw.template.js');
check(existsSync(swTemplatePath), 'Falta scripts/sw.template.js');
if (existsSync(swTemplatePath)) {
  const sw = await readFile(swTemplatePath, 'utf8');
  check(sw.includes("const CACHE = '__CACHE_VERSION__';"), 'scripts/sw.template.js: falta el marcador __CACHE_VERSION__');
  check(sw.includes('self.addEventListener'), 'scripts/sw.template.js: no parece un service worker');
}
check(!existsSync(path.join(root, 'public/sw.js')), 'public/sw.js debe generarse en build; elimina la copia manual');

const registryPath = path.join(root, 'docs/fuentes/registro-assets.csv');
if (existsSync(registryPath)) {
  const registry = parseCsv(await readFile(registryPath, 'utf8'));
  const header = registry.shift() || [];
  const urlIndex = header.indexOf('url');
  const notesIndex = header.indexOf('notas');
  const registeredUrls = new Set();
  const registeredIntegrity = new Set();
  for (const row of registry) {
    const url = row[urlIndex];
    if (!url) continue;
    registeredUrls.add(url);
    if (!url.startsWith('public/')) continue;
    const file = path.join(root, url);
    check(existsSync(file), `registro-assets: falta ${url}`);
    if (!existsSync(file)) continue;
    const notes = row[notesIndex] || '';
    const hash = notes.match(/SHA256\s+([a-f0-9]{64})/i)?.[1];
    if (hash) {
      const actual = createHash('sha256').update(await readFile(file)).digest('hex');
      check(actual === hash, `registro-assets: SHA256 desactualizado para ${url}`);
    }
    const size = Number(notes.match(/(\d+)\s+bytes/)?.[1]);
    if (Number.isFinite(size) && size > 0) {
      const actualSize = (await stat(file)).size;
      check(actualSize === size, `registro-assets: tamaño desactualizado para ${url}`);
    }
    if (hash && Number.isFinite(size) && size > 0) registeredIntegrity.add(url);
  }
  for (const { id, asset } of requiredAssets) {
    check(registeredUrls.has(asset), `${id}: ${asset} no está en docs/fuentes/registro-assets.csv`);
    if (registeredUrls.has(asset)) {
      check(
        registeredIntegrity.has(asset),
        `${id}: ${asset} no declara SHA256 y bytes en docs/fuentes/registro-assets.csv`,
      );
    }
  }
}

for (const warning of warnings) console.warn(`AVISO  ${warning}`);
for (const error of errors) console.error(`ERROR  ${error}`);
console.log(`Ciudades: ${index.length} · con modelo: ${index.filter((c) => c.availability === 'available').length}`);
for (const metric of modelMetrics.sort((a, b) => a.id.localeCompare(b.id) || String(a.level).localeCompare(String(b.level)))) {
  const label = metric.level == null ? 'fallback' : `LOD${metric.level}`;
  console.log(`  ${metric.id.padEnd(10)} ${label.padEnd(8)} ${metric.triangles.toLocaleString('es').padStart(9)} tris · ${(metric.bytes / 1024 / 1024).toFixed(2)} MB · ${metric.images} imágenes`);
}
console.log(`Validación: ${errors.length ? 'FALLÓ' : 'OK'}`);
if (errors.length) process.exit(1);
