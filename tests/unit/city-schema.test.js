import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checkCitySchema, checkIndexSchema } from '../../scripts/city-schema.mjs';

const readJson = (file) => JSON.parse(readFileSync(new URL(`../../public/cities/${file}`, import.meta.url), 'utf8'));
const index = readJson('index.json');
const caral = () => readJson('caral/city.json');

test('city schema: el catálogo y todas las fichas son válidos', () => {
  assert.deepEqual(checkIndexSchema(index), []);
  for (const entry of index) {
    assert.deepEqual(checkCitySchema(readJson(`${entry.id}/city.json`)), [], entry.id);
  }
});

test('city schema: detecta campos mal escritos y faltantes con su ruta', () => {
  const city = caral();
  city.tour[2].evidnce = city.tour[2].evidence;
  delete city.tour[2].evidence;
  assert.deepEqual(checkCitySchema(city), [
    'caral: tour[2]: falta el campo "evidence"',
    'caral: tour[2]: campo no reconocido "evidnce"',
  ]);
});

test('city schema: valida tipos, rangos y enumerados', () => {
  const city = caral();
  city.availability = 'avail';
  city.camera.fov = 0;
  city.camera.position = [0, 1];
  city.sources[0].url = 'http://example.com';
  const errors = checkCitySchema(city);
  assert.ok(errors.includes('caral: availability: debe ser uno de: available, research'));
  assert.ok(errors.includes('caral: camera.fov: debe ser > 0'));
  assert.ok(errors.includes('caral: camera.position: necesita al menos 3 elementos'));
  assert.ok(errors.includes('caral: sources[0].url: debe ser una URL https'));
});

test('city schema: aplica las reglas del estándar para ciudades disponibles', () => {
  const city = caral();
  city.tour.pop();
  city.qa = 'not-applicable';
  delete city.version;
  assert.deepEqual(checkCitySchema(city), [
    'caral: (raíz): una ciudad con maturity distinto de "research" necesita "version"',
    'caral: qa: una ciudad disponible no puede tener qa "not-applicable"',
    'caral: tour: el estándar pide seis paradas',
  ]);
});

test('city schema: una ficha en investigación no declara modelo', () => {
  const city = {
    id: 'pachacamac',
    name: 'Pachacamac',
    subtitle: 'Santuario',
    culture: 'Lima, Ychsma e Inca',
    period: '200–1533 d. C.',
    region: 'Lima',
    siteTypes: ['sanctuary'],
    availability: 'research',
    maturity: 'research',
    evidence: 'mixed',
    qa: 'not-applicable',
    summary: 'Ficha en investigación.',
    sources: [{ id: 'fuente', label: 'Fuente', url: 'https://example.com' }],
    model: 'cities/pachacamac/model.glb',
  };
  assert.deepEqual(checkCitySchema(city), [
    'pachacamac: (raíz): una ficha en investigación no debe declarar model, lod ni fallbackModel',
    'pachacamac: evidence: debe ser "not-applicable"',
  ]);
});

test('index schema: exige yearsAgo entero y rechaza campos heredados', () => {
  const entries = structuredClone(index);
  entries[0].yearsAgo = 4.5;
  entries[0].status = 'ready';
  const errors = checkIndexSchema(entries);
  assert.ok(errors.includes('index.json: [0].yearsAgo: debe ser de tipo integer'));
  assert.ok(errors.includes('index.json: [0]: campo no reconocido "status"'));
});
