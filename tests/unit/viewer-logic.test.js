import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  buildModelCandidates,
  classify,
  deviceProfile,
  hasWebgl2,
  isDoubleSided,
  isSingleSided,
  layerFor,
  materialKey,
  selectLodLevel,
} from '../../src/core/viewer-logic.js';
import {
  CAMERA_FAR_MARGIN,
  CAMERA_FAR_MIN,
  CAMERA_NEAR,
  cameraRange,
  easeInOutCubic,
  responsiveFov,
  shadowRadius,
} from '../../src/core/viewer/camera-math.js';

const CITY = {
  model: 'cities/demo/model_lod0.glb',
  fallbackModel: 'cities/demo/model.glb',
  lod: { default: 'auto', levels: { '0': 'cities/demo/model_lod0.glb', '1': 'cities/demo/model_lod1.glb' } },
};

test('selectLodLevel usa LOD0 en escritorio y LOD1 en móvil', () => {
  assert.equal(selectLodLevel(CITY, false), '0');
  assert.equal(selectLodLevel(CITY, true), '1');
});

test('selectLodLevel respeta ?lod, default fijo y ausencia de niveles', () => {
  assert.equal(selectLodLevel(CITY, true, '?lod=0'), '0');
  assert.equal(selectLodLevel(CITY, false, '?lod=1'), '1');
  assert.equal(selectLodLevel(CITY, false, '?lod=2'), '0');
  assert.equal(selectLodLevel({ ...CITY, lod: { default: '1', levels: CITY.lod.levels } }, false), '1');
  assert.equal(selectLodLevel({ ...CITY, lod: { default: 'missing', levels: CITY.lod.levels } }, false), '0');
  assert.equal(selectLodLevel({}, false), null);
});

test('buildModelCandidates mantiene orden y deduplica URLs', () => {
  assert.deepEqual(
    buildModelCandidates(CITY, false).map((item) => item.url),
    [
      'cities/demo/model_lod0.glb',
      'cities/demo/model_lod1.glb',
      'cities/demo/model.glb',
    ],
  );
  assert.deepEqual(
    buildModelCandidates(CITY, true).map((item) => item.url),
    [
      'cities/demo/model_lod1.glb',
      'cities/demo/model.glb',
      'cities/demo/model_lod0.glb',
    ],
  );
  assert.deepEqual(
    buildModelCandidates(
      { model: 'cities/demo/model_lod0.glb', fallbackModel: 'cities/demo/model_lod0.glb', lod: CITY.lod },
      false,
    ).map((item) => item.url),
    ['cities/demo/model_lod0.glb', 'cities/demo/model_lod1.glb'],
  );
});

test('buildModelCandidates no devuelve candidatos vacíos', () => {
  assert.deepEqual(buildModelCandidates({}, false), []);
});

test('classify reconoce terreno, props, referencia y ciudad', () => {
  assert.equal(classify('GEO-Caral_Terrain_01'), 'terrain');
  assert.equal(classify('MESH-Caral_Props_StoneBlock'), 'props');
  assert.equal(classify('GEO-Caral_Reference_HumanScale'), 'reference');
  assert.equal(classify('GEO-Caral_PlazaMayor'), 'city');
  assert.equal(classify(''), 'city');
});

test('layerFor busca en el objeto y en sus padres', () => {
  const parent = { userData: { layer: 'terrain' } };
  const child = { parent, userData: {} };
  assert.equal(layerFor(child), 'terrain');
  assert.equal(layerFor({ userData: { layer: 'city' } }), 'city');
  assert.equal(layerFor({ userData: { layer: '' }, parent: null }), null);
  assert.equal(layerFor(null), null);
});

test('materialKey e isDoubleSided aplican las reglas del visor', () => {
  assert.equal(materialKey({ name: 'MAT_Leaf.001' }), 'MAT_Leaf');
  assert.equal(materialKey(null), '');
  assert.equal(isDoubleSided({ name: 'MAT_Leaf' }), true);
  assert.equal(isDoubleSided({ name: 'MAT_Water' }), false);
  assert.equal(isDoubleSided({ name: 'MAT_LOD1_Stone' }), false);
  assert.equal(isDoubleSided({ name: 'MAT_Stone' }), false);
  assert.equal(isSingleSided({ name: 'MAT_Water' }), true);
  assert.equal(isSingleSided({ name: 'MAT_Stone' }), false);
});

test('deviceProfile detecta móvil, iPad, memoria, núcleos y pantalla pequeña', () => {
  const desktop = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (X11; Linux x86_64)', deviceMemory: 16, hardwareConcurrency: 8 },
    window: { screen: { width: 1920, height: 1080 }, matchMedia: () => ({ matches: false }) },
  });
  assert.equal(desktop.lowPower, false);

  const android = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (Linux; Android 13)', deviceMemory: 8, hardwareConcurrency: 8 },
    window: { screen: { width: 412, height: 915 }, matchMedia: () => ({ matches: true }) },
  });
  assert.equal(android.lowPower, true);

  const ipadDesktop = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (Macintosh)', maxTouchPoints: 5, deviceMemory: 8, hardwareConcurrency: 8 },
    window: { screen: { width: 1024, height: 1366 }, matchMedia: () => ({ matches: false }) },
  });
  assert.equal(ipadDesktop.lowPower, true);

  const lowMemory = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (X11; Linux x86_64)', deviceMemory: 4, hardwareConcurrency: 8 },
    window: { screen: { width: 1920, height: 1080 }, matchMedia: () => ({ matches: false }) },
  });
  assert.equal(lowMemory.lowPower, true);

  const fewCores = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (X11; Linux x86_64)', deviceMemory: 16, hardwareConcurrency: 4 },
    window: { screen: { width: 1920, height: 1080 }, matchMedia: () => ({ matches: false }) },
  });
  assert.equal(fewCores.lowPower, true);

  const smallCoarse = deviceProfile({
    navigator: { userAgent: 'Mozilla/5.0 (X11; Linux x86_64)', deviceMemory: 16, hardwareConcurrency: 8 },
    window: { screen: { width: 600, height: 900 }, matchMedia: () => ({ matches: true }) },
  });
  assert.equal(smallCoarse.lowPower, true);
});

test('hasWebgl2 detecta el contexto y tolera navegadores sin WebGL', () => {
  let lost = false;
  const context = { getExtension: () => ({ loseContext: () => { lost = true; } }) };
  const doc = (getContext) => ({ createElement: () => ({ getContext }) });
  assert.equal(hasWebgl2(doc((type) => (type === 'webgl2' ? context : null))), true);
  assert.equal(lost, true);
  assert.equal(hasWebgl2(doc(() => null)), false);
  assert.equal(hasWebgl2(doc(() => { throw new Error('bloqueado'); })), false);
  assert.equal(hasWebgl2(undefined), false);
});

test('cameraRange: respeta near/far explícitos de city.camera', () => {
  assert.deepEqual(cameraRange({ camera: { near: 0.5, far: 900 } }, { fogFar: 260, maxDistance: 180 }), { near: 0.5, far: 900 });
});

test('cameraRange: ajusta near a la parada más cercana y far a niebla u órbita', () => {
  const city = {
    fog: { near: 10, far: 400 },
    tour: [
      { camera: { position: [0, 0, 0.6], target: [0, 0, 0] } },
      { camera: { position: [0, 30, 0], target: [0, 0, 0] } },
      { camera: { position: [0, 'x', 0], target: [0, 0, 0] } },
    ],
  };
  const range = cameraRange(city, { fogFar: 260, maxDistance: 180 });
  assert.ok(Math.abs(range.near - 0.2) < 1e-9);
  assert.equal(range.far, 400 * CAMERA_FAR_MARGIN);
  assert.deepEqual(cameraRange({}, { fogFar: 100, maxDistance: 300 }), { near: CAMERA_NEAR, far: 300 * CAMERA_FAR_MARGIN });
  assert.equal(cameraRange({}, {}).far, CAMERA_FAR_MIN * CAMERA_FAR_MARGIN);
});

test('easeInOutCubic: extremos y punto medio', () => {
  assert.equal(easeInOutCubic(0), 0);
  assert.equal(easeInOutCubic(0.5), 0.5);
  assert.equal(easeInOutCubic(1), 1);
  assert.ok(easeInOutCubic(0.25) < 0.25 && easeInOutCubic(0.75) > 0.75);
});

test('responsiveFov: abre el campo solo en pantallas verticales, con tope 60', () => {
  assert.equal(responsiveFov(45, 16 / 9), 45);
  assert.equal(responsiveFov(20, 0.5), 44);
  assert.equal(responsiveFov(45, 0.5), 60);
});

test('shadowRadius: cubre la huella y la sombra más larga, mínimo 20', () => {
  assert.equal(shadowRadius({ x: 1, y: 0, z: 1 }, [[10, 100, 0]]), 20);
  // sombra = 10 * 100 / 10 = 100; huella = 40/2 = 20; +4 de margen.
  assert.equal(shadowRadius({ x: 40, y: 10, z: 20 }, [[100, 10, 0], [0, 100, 10]]), 124);
});
