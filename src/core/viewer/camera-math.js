// Cálculos puros de cámara y sombras del visor (sin Three.js, con pruebas unitarias).
export const CAMERA_NEAR = 0.3;
export const CAMERA_FAR_MIN = 200;
export const CAMERA_FAR_MARGIN = 1.15;

// near/far de la cámara: city.camera manda; si no, near se ajusta a la parada
// más cercana y far cubre la niebla y la distancia máxima de órbita.
export function cameraRange(city, { fogFar, maxDistance } = {}) {
  const config = city?.camera || {};
  const far = Number.isFinite(city?.fog?.far) ? city.fog.far : fogFar;
  const orbit = Number.isFinite(city?.maxDistance) ? city.maxDistance : maxDistance;
  let minStopDistance = Infinity;
  for (const stop of city?.tour || []) {
    const position = stop.camera?.position;
    const target = stop.camera?.target;
    if (!Array.isArray(position) || !Array.isArray(target)) continue;
    if (position.length < 3 || target.length < 3) continue;
    if (!position.every(Number.isFinite) || !target.every(Number.isFinite)) continue;
    minStopDistance = Math.min(
      minStopDistance,
      Math.hypot(position[0] - target[0], position[1] - target[1], position[2] - target[2]),
    );
  }
  return {
    near: Number.isFinite(config.near)
      ? config.near
      : Math.max(0.01, Math.min(CAMERA_NEAR, minStopDistance / 3)),
    far: Number.isFinite(config.far)
      ? config.far
      : Math.max(far ?? CAMERA_FAR_MIN, orbit ?? 0, CAMERA_FAR_MIN) * CAMERA_FAR_MARGIN,
  };
}

export function easeInOutCubic(t) {
  return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
}

// En pantallas verticales se abre el campo de visión para que quepa la ciudad.
export function responsiveFov(baseFov, aspect) {
  return aspect < 0.8 ? Math.min(60, baseFov * 2.2) : baseFov;
}

// Radio del frustum de sombras: la huella del modelo más la sombra más larga
// que proyecta su altura con cualquiera de las posiciones del sol.
export function shadowRadius(size, sunOffsets) {
  const maxShadow = Math.max(
    ...sunOffsets.map((offset) => {
      const horizontal = Math.hypot(offset[0], offset[2]);
      return (size.y * horizontal) / Math.max(10, offset[1]);
    }),
  );
  return Math.max(20, Math.max(size.x, size.z) / 2 + maxShadow + 4);
}
