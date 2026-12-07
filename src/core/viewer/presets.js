// Presets de hora del día. Una ciudad puede sobrescribir fill, hemiIntensity y
// envIntensity con `lighting` (global o por preset) en city.json.
export const TIME_PRESETS = {
  morning: {
    offset: [-120, 70, 100],
    sun: 0xffd2a0,
    sunIntensity: 5.0,
    hemiSky: 0xd8d8d8,
    hemiGround: 0x6a5a48,
    hemiIntensity: 0.05,
    fill: 0.08,
    skyTop: 0x4a7fb5,
    skyHorizon: 0x9fc2dc,
    skyGround: 0xaec4d2,
    fog: 0xc8d2d8,
    exposure: 1.05,
    envIntensity: 0.18,
    backgroundIntensity: 1.0,
  },
  noon: {
    offset: [50, 125, 10],
    sun: 0xfff2dc,
    sunIntensity: 3.8,
    hemiSky: 0xdfeeff,
    hemiGround: 0x7a6748,
    hemiIntensity: 0.08,
    fill: 0.25,
    skyTop: 0x2c6ba8,
    skyHorizon: 0x80a8c8,
    skyGround: 0xb89660,
    fog: 0xc4d2da,
    exposure: 0.85,
    envIntensity: 0.8,
  },
  dusk: {
    offset: [-110, 40, 20],
    sun: 0xff9a5a,
    sunIntensity: 2.4,
    hemiSky: 0xf0b48b,
    hemiGround: 0x4a3624,
    hemiIntensity: 0.12,
    fill: 0.2,
    skyTop: 0x33365f,
    skyHorizon: 0xd98e66,
    skyGround: 0x6a4630,
    fog: 0xc98f6a,
    exposure: 0.9,
    envIntensity: 0.65,
  },
  night: {
    offset: [25, 90, -65],
    sun: 0xa8c0ff,
    sunIntensity: 1.0,
    hemiSky: 0x4a5f85,
    hemiGround: 0x2a2420,
    hemiIntensity: 0.3,
    fill: 0.2,
    skyTop: 0x0b1424,
    skyHorizon: 0x243552,
    skyGround: 0x161a22,
    fog: 0x1a2438,
    exposure: 0.9,
    envIntensity: 0.52,
    backgroundIntensity: 1.1,
  },
};

export const DEFAULT_TIME = 'morning';

export const SHADOW_MAP_SIZE = {
  desktop: 2048,
  mobile: 1024,
};

export function resolveTimePreset(name) {
  const key = TIME_PRESETS[name] ? name : DEFAULT_TIME;
  return { key, preset: TIME_PRESETS[key] };
}

export function lightingOverrides(city, key) {
  return city?.lighting?.[key] ?? city?.lighting ?? {};
}
