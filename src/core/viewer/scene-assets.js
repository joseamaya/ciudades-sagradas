import * as THREE from 'three';

const STARS_RADIUS = 180;
const STARS_COUNT = 1400;

export function makeSkyTexture(topHex, horizonHex, groundHex) {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 512;
  const context = canvas.getContext('2d');
  const gradient = context.createLinearGradient(0, 0, 0, canvas.height);
  gradient.addColorStop(0, new THREE.Color(topHex).getStyle());
  gradient.addColorStop(0.46, new THREE.Color(horizonHex).getStyle());
  gradient.addColorStop(0.58, new THREE.Color(horizonHex).getStyle());
  gradient.addColorStop(1, new THREE.Color(groundHex).getStyle());
  context.fillStyle = gradient;
  context.fillRect(0, 0, canvas.width, canvas.height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.mapping = THREE.EquirectangularReflectionMapping;
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

export function makeSandTexture() {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const context = canvas.getContext('2d');
  const image = context.createImageData(size, size);
  for (let i = 0; i < image.data.length; i += 4) {
    let value = 0.82 + Math.random() * 0.18;
    if (Math.random() < 0.025) value *= 0.82;
    const tone = Math.round(value * 255);
    image.data[i] = tone;
    image.data[i + 1] = tone;
    image.data[i + 2] = tone;
    image.data[i + 3] = 255;
  }
  context.putImageData(image, 0, 0);
  const texture = new THREE.CanvasTexture(canvas);
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

export function createGround(sandTexture) {
  const groundSand = sandTexture.clone();
  groundSand.needsUpdate = true;
  groundSand.repeat.set(80, 80);
  const material = new THREE.MeshStandardMaterial({
    color: 0xd0b892,
    map: groundSand,
    roughness: 1,
    metalness: 0,
    polygonOffset: true,
    polygonOffsetFactor: 1,
    polygonOffsetUnits: 1,
  });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), material);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.36;
  ground.receiveShadow = true;
  return ground;
}

export function createStars() {
  const positions = [];
  for (let i = 0; i < STARS_COUNT; i += 1) {
    const theta = Math.random() * Math.PI * 2;
    const phi = Math.acos(THREE.MathUtils.randFloat(0.05, 0.75));
    positions.push(
      STARS_RADIUS * Math.sin(phi) * Math.cos(theta),
      STARS_RADIUS * Math.cos(phi),
      STARS_RADIUS * Math.sin(phi) * Math.sin(theta),
    );
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  const stars = new THREE.Points(
    geometry,
    new THREE.PointsMaterial({ color: 0xffffff, size: 0.55, transparent: true, opacity: 0.8, depthWrite: false, fog: false }),
  );
  stars.visible = false;
  return stars;
}
