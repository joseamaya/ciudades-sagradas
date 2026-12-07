import * as THREE from 'three';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { buildModelCandidates, classify, deviceProfile, layerFor } from './viewer-logic.js';
import {
  CAMERA_FAR_MARGIN,
  CAMERA_FAR_MIN,
  CAMERA_NEAR,
  cameraRange,
  easeInOutCubic,
  responsiveFov,
  shadowRadius,
} from './viewer/camera-math.js';
import { describeEnvironment } from './viewer/environment-report.js';
import { collectModelStats, disposeObject, prepareMesh, resourceBytes } from './viewer/model.js';
import { DEFAULT_TIME, lightingOverrides, resolveTimePreset, SHADOW_MAP_SIZE, TIME_PRESETS } from './viewer/presets.js';
import { createGround, createStars, makeSandTexture, makeSkyTexture } from './viewer/scene-assets.js';

export class CityViewer {
  constructor(container, { onProgress, onReady, onError } = {}) {
    this.container = container;
    this.onProgress = onProgress;
    this.onReady = onReady;
    this.onError = onError;
    this.city = null;
    this.cityLights = [];
    this.model = null;
    this.meshes = [];
    this.flight = null;
    this.timeOfDay = DEFAULT_TIME;
    this.baseFov = 45;
    this.stars = null;
    this.sandTexture = makeSandTexture();
    this.profile = deviceProfile();
    this.lowPower = this.profile.lowPower;
    const params = new URLSearchParams(window.location.search);
    this.flags = {
      noGround: params.has('noground'),
      noShadows: params.has('noshadows'),
    };
    this.lodLevel = null;
    this.modelUrl = null;
    this.modelTriangles = 0;
    this.modelBytes = null;
    this.loadStartedAt = performance.now();
    this.loadMs = null;
    this.stats = { fps: 0, frameMs: 0, calls: 0, trianglesDrawn: 0 };
    this._frameCount = 0;
    this._frameAccum = 0;
    this._lastRender = 0;
    this._framesRendered = 0;
    this._needsRender = true;
    this._continuousRender = false;
    this._rendering = false;
    this.skyCache = new Map();
    this.envCache = new Map();
    this._destroyed = false;

    this.renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.lowPower ? 1.25 : 1.5));
    this.renderer.setSize(container.clientWidth, container.clientHeight, false);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.AgXToneMapping;
    this.renderer.toneMappingExposure = 0.9;
    this.renderer.shadowMap.enabled = !this.flags.noShadows;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.shadowMap.needsUpdate = true;
    container.appendChild(this.renderer.domElement);

    this._onContextRestored = () => {
      this.renderer.shadowMap.needsUpdate = true;
      this._needsRender = true;
    };
    this.renderer.domElement.addEventListener('webglcontextrestored', this._onContextRestored);

    this.pmrem = new THREE.PMREMGenerator(this.renderer);
    this.pmrem.compileEquirectangularShader();

    this.dracoLoader = new DRACOLoader();
    this.dracoLoader.setDecoderPath(new URL('draco/', document.baseURI).href);

    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog(0xb9c5c9, 110, 260);

    this.camera = new THREE.PerspectiveCamera(
      45,
      container.clientWidth / container.clientHeight,
      CAMERA_NEAR,
      CAMERA_FAR_MIN * CAMERA_FAR_MARGIN,
    );
    this.camera.position.set(24, 17, -26);

    this.reducedMotion =
      window.matchMedia?.('(prefers-reduced-motion: reduce)').matches === true;
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.target.set(2, 4, -5);
    this.controls.enableDamping = !this.reducedMotion;
    this.controls.dampingFactor = 0.07;
    this.controls.screenSpacePanning = false;
    this.controls.minDistance = 5;
    this.controls.maxDistance = 180;
    this.controls.maxPolarAngle = Math.PI * 0.495;
    this.controls.update();
    this.controls.addEventListener('change', () => this._invalidate());

    this._buildLights();
    this._buildGround();
    this._buildStars();
    this._applyTime(DEFAULT_TIME);
    this._onResize = () => this.resize();
    window.addEventListener('resize', this._onResize);
    this._animate = this._animate.bind(this);
    this.renderer.setAnimationLoop(this._animate);
  }

  _buildLights() {
    this.scene.add(new THREE.AmbientLight(0xffffff, 0.04));

    this.hemi = new THREE.HemisphereLight(0xcfe4f2, 0x8a7550, 0.1);
    this.scene.add(this.hemi);

    this.sun = new THREE.DirectionalLight(0xffdcb3, 3.6);
    this.sun.position.set(120, 70, -100);
    this.sun.castShadow = !this.flags.noShadows;
    const shadowSize = this.lowPower ? SHADOW_MAP_SIZE.mobile : SHADOW_MAP_SIZE.desktop;
    this.sun.shadow.mapSize.set(shadowSize, shadowSize);
    this.sun.shadow.camera.near = 1;
    this.sun.shadow.camera.far = 400;
    this.sun.shadow.camera.left = -50;
    this.sun.shadow.camera.right = 50;
    this.sun.shadow.camera.top = 50;
    this.sun.shadow.camera.bottom = -50;
    this.sun.shadow.bias = -0.0005;
    this.sun.shadow.normalBias = 0.035;
    this.scene.add(this.sun);

    this.sunTarget = new THREE.Object3D();
    this.scene.add(this.sunTarget);
    this.sun.target = this.sunTarget;

    this.fill = new THREE.DirectionalLight(0xd8d8d8, 0.08);
    this.fill.position.set(35, 40, -25);
    this.scene.add(this.fill);
  }

  _buildGround() {
    this.ground = createGround(this.sandTexture);
    this.ground.visible = !this.flags.noGround;
    this.scene.add(this.ground);
  }

  _applyGround(city) {
    const config = city.ground || {};
    this.ground.visible = config.enabled !== false && !this.flags.noGround;
    if (Number.isFinite(config.y)) this.ground.position.y = config.y;
    if (typeof config.color === 'string') this.ground.material.color.set(config.color);
  }

  _applyFog(city) {
    if (!this.scene.fog) return;
    const config = city.fog || {};
    if (Number.isFinite(config.near)) this.scene.fog.near = config.near;
    if (Number.isFinite(config.far)) this.scene.fog.far = config.far;
  }

  _applyCameraRange(city) {
    const { near, far } = cameraRange(city, {
      fogFar: this.scene.fog?.far,
      maxDistance: this.controls.maxDistance,
    });
    this.camera.near = near;
    this.camera.far = far;
    this.camera.updateProjectionMatrix();
  }

  _buildStars() {
    this.stars = createStars();
    this.scene.add(this.stars);
  }

  _skyFor(name) {
    if (!this.skyCache.has(name)) {
      const preset = TIME_PRESETS[name];
      const sky = makeSkyTexture(preset.skyTop, preset.skyHorizon, preset.skyGround);
      const envTarget = this.pmrem.fromEquirectangular(sky);
      this.skyCache.set(name, sky);
      this.envCache.set(name, envTarget);
    }
    return { sky: this.skyCache.get(name), envTarget: this.envCache.get(name) };
  }

  _positionSun() {
    const { preset } = resolveTimePreset(this.timeOfDay);
    this.sun.position.set(
      this.sunTarget.position.x + preset.offset[0],
      this.sunTarget.position.y + preset.offset[1],
      this.sunTarget.position.z + preset.offset[2],
    );
  }

  _invalidate() {
    this._needsRender = true;
  }

  setContinuousRender(enabled) {
    this._continuousRender = Boolean(enabled);
    if (!this._continuousRender) return;
    this._needsRender = true;
    this._lastRender = 0;
    this._frameAccum = 0;
    this._frameCount = 0;
  }

  _applyTime(name) {
    const { key, preset } = resolveTimePreset(name);
    this.timeOfDay = key;
    this._positionSun();
    this.sun.color.setHex(preset.sun);
    this.sun.intensity = preset.sunIntensity;
    this.hemi.color.setHex(preset.hemiSky);
    this.hemi.groundColor.setHex(preset.hemiGround);
    const overrides = lightingOverrides(this.city, key);
    this.hemi.intensity = overrides.hemiIntensity ?? preset.hemiIntensity;
    this.fill.intensity = overrides.fill ?? preset.fill;
    const { sky, envTarget } = this._skyFor(key);
    this.scene.background = sky;
    this.scene.environment = envTarget.texture;
    this.scene.environmentIntensity = overrides.envIntensity ?? preset.envIntensity ?? 0.8;
    this.scene.backgroundIntensity = preset.backgroundIntensity ?? 1;
    if (this.scene.fog) this.scene.fog.color.setHex(preset.fog);
    this.renderer.toneMappingExposure = preset.exposure;
    this.renderer.shadowMap.needsUpdate = true;
    this.stars.visible = key === 'night';
    this._invalidate();
  }

  setTimeOfDay(name) {
    this._applyTime(name);
  }

  setLayer(id, visible) {
    for (const mesh of this.meshes) {
      if (mesh.userData.layer === id) mesh.visible = visible;
    }
    this.renderer.shadowMap.needsUpdate = true;
    this._invalidate();
  }

  setCamera(data, immediate = true) {
    if (!data) return;
    if (data.fov) {
      this.baseFov = data.fov;
      this._applyFov();
    }
    const position = new THREE.Vector3(...data.position);
    const target = new THREE.Vector3(...data.target);
    if (immediate) {
      this.camera.position.copy(position);
      this.controls.target.copy(target);
      this.controls.update();
      this._invalidate();
      return;
    }
    this.flyTo(data);
  }

  flyTo(data, duration = 1600) {
    if (!data) return;
    if (this.reducedMotion) {
      this.setCamera(data, true);
      return;
    }
    if (data.fov) {
      this.baseFov = data.fov;
      this._applyFov();
    }
    this.flight = {
      start: performance.now(),
      duration,
      fromPosition: this.camera.position.clone(),
      toPosition: new THREE.Vector3(...data.position),
      fromTarget: this.controls.target.clone(),
      toTarget: new THREE.Vector3(...data.target),
    };
    this.controls.enabled = false;
    this._invalidate();
  }

  _updateFlight(now) {
    if (!this.flight) return;
    const t = Math.min(1, (now - this.flight.start) / this.flight.duration);
    const eased = easeInOutCubic(t);
    this.camera.position.lerpVectors(this.flight.fromPosition, this.flight.toPosition, eased);
    this.controls.target.lerpVectors(this.flight.fromTarget, this.flight.toTarget, eased);
    if (t >= 1) {
      this.flight = null;
      this.controls.enabled = true;
    }
  }

  _loadGltf(loader, url) {
    return new Promise((resolve, reject) => {
      loader.load(
        url,
        resolve,
        (event) => {
          if (this._destroyed) return;
          if (event.total && this.onProgress) this.onProgress(event.loaded / event.total);
        },
        reject,
      );
    });
  }

  async load(city) {
    if (this._destroyed) return;
    this._clearCityLights();
    this.city = city;
    this._applyGround(city);
    this._applyFog(city);
    this._applyCameraRange(city);
    this._applyTime(this.timeOfDay);
    if (Number.isFinite(city.minDistance)) this.controls.minDistance = city.minDistance;
    if (Number.isFinite(city.maxDistance)) this.controls.maxDistance = city.maxDistance;
    this.loadStartedAt = performance.now();
    const candidates = buildModelCandidates(city, this.lowPower);
    if (!candidates.length) return;

    const loader = new GLTFLoader();
    loader.setDRACOLoader(this.dracoLoader);
    let gltf = null;
    let loadedLevel = null;
    let lastError = null;
    for (const candidate of candidates) {
      if (this._destroyed) break;
      try {
        const loaded = await this._loadGltf(loader, new URL(candidate.url, document.baseURI).href);
        if (this._destroyed) {
          disposeObject(loaded.scene);
          return;
        }
        gltf = loaded;
        loadedLevel = candidate.level;
        this.modelUrl = candidate.url;
        break;
      } catch (error) {
        lastError = error;
        if (this._destroyed) return;
        console.warn(`No se pudo cargar ${candidate.url}`, error);
      }
    }
    if (this._destroyed) {
      if (gltf) disposeObject(gltf.scene);
      return;
    }
    if (!gltf) {
      if (this.onError) this.onError(lastError);
      throw lastError;
    }

    this.lodLevel = loadedLevel;
    const model = gltf.scene;
    const scale = city.scale ?? 1;
    const verticalScale = city.verticalScale ?? 1;
    model.scale.set(scale, scale * verticalScale, scale);
    model.traverse((object) => {
      if (!object.isMesh) return;
      prepareMesh(object, layerFor(object) || classify(object.name));
      this.meshes.push(object);
    });
    this.model = model;
    this.scene.add(model);
    this._buildCityLights(city);
    Object.assign(this, collectModelStats(model));
    for (const layer of city.layers || []) {
      if (layer.default === false) this.setLayer(layer.id, false);
    }
    this.setCamera(city.camera || { position: [24, 17, -26], target: [2, 4, -5], fov: 45 });
    this._fitShadowsToModel();
    this.renderer.shadowMap.needsUpdate = true;
    this.renderer.render(this.scene, this.camera);
    this._invalidate();
    this.loadMs = performance.now() - this.loadStartedAt;
    this.modelBytes = resourceBytes(this.modelUrl);
    if (this.onReady) this.onReady();
  }

  _clearCityLights() {
    for (const light of this.cityLights.splice(0)) {
      this.scene.remove(light);
      light.dispose?.();
    }
  }

  _buildCityLights(city) {
    for (const spec of city.lights || []) {
      if (spec.type !== 'point') continue;
      const light = new THREE.PointLight(
        new THREE.Color(spec.color || 0xffd8a8),
        spec.intensity ?? 6,
        spec.distance ?? 2.2,
        spec.decay ?? 2,
      );
      light.position.fromArray(spec.position || [0, 1, 0]);
      this.scene.add(light);
      this.cityLights.push(light);
    }
  }

  _fitShadowsToModel() {
    if (!this.model) return;
    this.model.updateMatrixWorld(true);
    const box = new THREE.Box3();
    const temp = new THREE.Box3();
    for (const mesh of this.meshes) {
      if (!mesh.castShadow) continue;
      temp.setFromObject(mesh);
      box.union(temp);
    }
    if (box.isEmpty()) box.setFromObject(this.model);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const radius = shadowRadius(size, Object.values(TIME_PRESETS).map((preset) => preset.offset));
    this.sunTarget.position.set(center.x, 0, center.z);
    this.sun.shadow.camera.left = -radius;
    this.sun.shadow.camera.right = radius;
    this.sun.shadow.camera.top = radius;
    this.sun.shadow.camera.bottom = -radius;
    this.sun.shadow.camera.near = 1;
    this.sun.shadow.camera.far = 400;
    this.sun.shadow.camera.updateProjectionMatrix();
    this._positionSun();
    this.renderer.shadowMap.needsUpdate = true;
  }

  getEnvironment() {
    return describeEnvironment(this.renderer);
  }

  getMetrics() {
    return {
      ready: Boolean(this.model),
      lod: this.lodLevel,
      modelUrl: this.modelUrl,
      lowPower: this.lowPower,
      profile: this.profile,
      viewport: {
        width: this.renderer.domElement.width,
        height: this.renderer.domElement.height,
      },
      cssViewport: {
        width: this.container.clientWidth,
        height: this.container.clientHeight,
      },
      pixelRatio: this.renderer.getPixelRatio(),
      shadowMapSize: [this.sun?.shadow?.mapSize?.x ?? null, this.sun?.shadow?.mapSize?.y ?? null],
      shadowAutoUpdate: this.renderer.shadowMap.autoUpdate,
      flags: this.flags,
      meshes: this.meshCount ?? this.meshes.length,
      materials: this.materialCount ?? null,
      textures: this.textureCount ?? null,
      textureMB: this.textureMB ?? null,
      modelTriangles: this.modelTriangles,
      calls: this.stats.calls,
      trianglesDrawn: this.stats.trianglesDrawn,
      fps: this.stats.fps,
      frameMs: this.stats.frameMs,
      framesRendered: this._framesRendered,
      rendering: this._rendering,
      loadMs: this.loadMs == null ? null : Math.round(this.loadMs),
      modelBytes: this.modelBytes,
      timeOfDay: this.timeOfDay,
      layers: Object.fromEntries(
        [...new Set(this.meshes.map((mesh) => mesh.userData.layer))]
          .filter(Boolean)
          .map((layer) => [layer, this.meshes.some((mesh) => mesh.userData.layer === layer && mesh.visible)]),
      ),
    };
  }

  _applyFov() {
    const aspect = this.container.clientWidth / Math.max(1, this.container.clientHeight);
    const fov = responsiveFov(this.baseFov, aspect);
    if (this.camera.fov !== fov) {
      this.camera.fov = fov;
      this.camera.updateProjectionMatrix();
    }
  }

  resize() {
    if (this._destroyed) return;
    const width = this.container.clientWidth;
    const height = this.container.clientHeight;
    if (!width || !height) return;
    this.camera.aspect = width / height;
    this._applyFov();
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height, false);
    this._invalidate();
  }

  _animate(now) {
    if (this._destroyed) return;
    this._updateFlight(now);
    const controlsChanged = this.controls.update();
    const shouldRender =
      this._continuousRender ||
      this._needsRender ||
      Boolean(this.flight) ||
      controlsChanged;

    if (!shouldRender) {
      this._rendering = false;
      if (this._lastRender) {
        this._lastRender = 0;
        this._frameAccum = 0;
        this._frameCount = 0;
      }
      return;
    }

    this._rendering = true;
    this._needsRender = false;
    this._framesRendered += 1;
    this.renderer.render(this.scene, this.camera);

    const render = this.renderer.info.render;
    this.stats.calls = render.calls;
    this.stats.trianglesDrawn = render.triangles;

    if (this._lastRender) {
      const delta = now - this._lastRender;
      if (delta > 0 && delta < 1000) {
        this._frameAccum += delta;
        this._frameCount += 1;
        if (this._frameAccum >= 500) {
          this.stats.fps = +((this._frameCount * 1000) / this._frameAccum).toFixed(1);
          this.stats.frameMs = +(this._frameAccum / this._frameCount).toFixed(2);
          this._frameAccum = 0;
          this._frameCount = 0;
        }
      }
    }
    this._lastRender = now;
  }

  dispose() {
    if (this._destroyed) return;
    this._destroyed = true;
    this._clearCityLights();
    this.renderer.setAnimationLoop(null);
    window.removeEventListener('resize', this._onResize);
    this.renderer.domElement.removeEventListener('webglcontextrestored', this._onContextRestored);
    this.controls.dispose();
    disposeObject(this.scene);
    for (const target of this.envCache.values()) target.dispose();
    for (const sky of this.skyCache.values()) sky.dispose();
    this.envCache.clear();
    this.skyCache.clear();
    this.dracoLoader.dispose();
    this.pmrem.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
    this.renderer.domElement.remove();
    this.sandTexture?.dispose();
    this.meshes = [];
    this.model = null;
  }
}
