import * as THREE from 'three';
import { isDoubleSided, isSingleSided, materialKey } from '../viewer-logic.js';

function materialsOf(object) {
  return Array.isArray(object.material) ? object.material : [object.material];
}

export function prepareMaterial(material) {
  if (!material) return;
  const key = materialKey(material);

  if (material.userData.__cityPrepared) return;
  material.userData.__cityPrepared = true;

  if (/(?:^|_)(Fire)$/i.test(key) && material.emissive) {
    material.emissive.setHex(0xff5a10);
    material.emissiveIntensity = 1.3;
    material.color.setHex(0x2a0a02);
    material.roughness = 0.6;
  }

  if (isSingleSided(material)) {
    // La transmisión fuerza una pasada extra de toda la escena en Three.js.
    material.transmission = 0;
    material.transparent = false;
    material.opacity = 1.0;
    material.roughness = 0.2;
    material.metalness = 0.05;
    material.side = THREE.FrontSide;
    material.forceSinglePass = true;
    material.depthWrite = true;
  } else {
    material.side = isDoubleSided(material) ? THREE.DoubleSide : THREE.FrontSide;
  }

  material.needsUpdate = true;
}

export function prepareMesh(mesh, layer) {
  mesh.userData.layer = layer;
  mesh.castShadow = layer !== 'terrain';
  mesh.receiveShadow = true;
  for (const material of materialsOf(mesh)) prepareMaterial(material);
}

// Conteo de mallas, materiales y texturas; la VRAM es una estimación RGBA8 + mipmaps.
export function collectModelStats(model) {
  const materials = new Set();
  const textures = new Set();
  const images = new Set();
  let meshes = 0;
  let triangles = 0;
  let textureBytes = 0;
  model.traverse((object) => {
    if (!object.isMesh) return;
    meshes += 1;
    const geometry = object.geometry;
    if (geometry?.index) triangles += geometry.index.count / 3;
    else if (geometry?.attributes?.position) triangles += geometry.attributes.position.count / 3;
    for (const material of materialsOf(object)) {
      if (!material) continue;
      materials.add(material.uuid);
      for (const value of Object.values(material)) {
        if (!value?.isTexture || textures.has(value.uuid)) continue;
        textures.add(value.uuid);
        const image = value.image;
        if (image?.width && image?.height && !images.has(image)) {
          images.add(image);
          textureBytes += image.width * image.height * 4;
        }
      }
    }
  });
  return {
    meshCount: meshes,
    materialCount: materials.size,
    textureCount: textures.size,
    textureMB: +(textureBytes * 4 / 3 / 1024 / 1024).toFixed(1),
    modelTriangles: Math.round(triangles),
  };
}

export function disposeObject(root) {
  if (!root) return;
  root.traverse((object) => {
    if (object.geometry) object.geometry.dispose();
    for (const material of materialsOf(object)) {
      if (!material) continue;
      for (const value of Object.values(material)) {
        if (value?.isTexture) value.dispose();
      }
      material.dispose();
    }
  });
}

export function resourceBytes(url) {
  if (!url) return null;
  const absolute = new URL(url, document.baseURI).href;
  const entry = performance
    .getEntriesByType('resource')
    .filter((item) => item.name === absolute)
    .at(-1);
  if (!entry) return null;
  return entry.encodedBodySize || entry.transferSize || null;
}
