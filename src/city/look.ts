// Estações do ano: céu, chão, luz e clima por cena, com transição suave entre cenas.

import { easeInOutSine, hexToRgb, lerp, progress, type RGB } from '../anim';
import { FPS, sceneAt, TIMELINE } from '../timeline';

type LookDef = {
  skyTop: string;
  skyBottom: string;
  ground: string;
  hemiSky: string;
  hemiGround: string;
  hemi: number;
  sun: string;
  sunIntensity: number;
  /** elevação do sol (rad) */
  sunEl: number;
  tree: string;
  /** 0 = dia, 1 = noite (janelas acesas) */
  night: number;
  /** neve a cair (0..1) */
  snow: number;
  /** folhas a cair (0..1) */
  leaves: number;
  /** neve no chão e nas copas (0..1) */
  snowCover: number;
};

const WINTER: LookDef = {
  skyTop: '#8fb6dd', skyBottom: '#e9eff5', ground: '#d5dde3', hemiSky: '#e3ecf5', hemiGround: '#8f9ba6', hemi: 1.1,
  sun: '#fff3e2', sunIntensity: 2.1, sunEl: 0.55, tree: '#4b765c', night: 0, snow: 1, leaves: 0, snowCover: 1,
};

const LOOKS: Record<string, LookDef> = {
  abertura: {
    skyTop: '#1b2547', skyBottom: '#f0a070', ground: '#aeb7c2', hemiSky: '#6f7fae', hemiGround: '#5b5560', hemi: 0.7,
    sun: '#ffab73', sunIntensity: 1.5, sunEl: 0.16, tree: '#3e6250', night: 0.65, snow: 0.25, leaves: 0, snowCover: 1,
  },
  'm01': WINTER,
  'm02': { ...WINTER, ground: '#cfd8d8', snow: 0.35, snowCover: 0.7 },
  'm03': {
    skyTop: '#7fbbe8', skyBottom: '#e4f1fa', ground: '#a8c88f', hemiSky: '#e0eef8', hemiGround: '#7d8f6c', hemi: 1.15,
    sun: '#fff6e8', sunIntensity: 2.3, sunEl: 0.7, tree: '#5f9b5e', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm04': {
    skyTop: '#78b7ea', skyBottom: '#e2f1fb', ground: '#9dcb80', hemiSky: '#e3f0fa', hemiGround: '#7a9168', hemi: 1.15,
    sun: '#fff5e4', sunIntensity: 2.4, sunEl: 0.75, tree: '#72b062', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm05': {
    skyTop: '#86a9c9', skyBottom: '#dfe8ef', ground: '#93c475', hemiSky: '#dfe7ee', hemiGround: '#768a66', hemi: 1.0,
    sun: '#f4efe6', sunIntensity: 1.9, sunEl: 0.8, tree: '#5aa354', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm06': {
    skyTop: '#62b2f0', skyBottom: '#d8eefc', ground: '#8cbf62', hemiSky: '#e4f2fc', hemiGround: '#7e9157', hemi: 1.2,
    sun: '#fff0d4', sunIntensity: 2.7, sunEl: 0.9, tree: '#4f9a4a', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm07': {
    skyTop: '#5aaef0', skyBottom: '#ffe9c9', ground: '#93bd5e', hemiSky: '#f2ecdc', hemiGround: '#82905a', hemi: 1.2,
    sun: '#ffe9c4', sunIntensity: 2.8, sunEl: 0.85, tree: '#559a45', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm08': {
    skyTop: '#68b0e6', skyBottom: '#fbe8cc', ground: '#a6bd5f', hemiSky: '#f0eadb', hemiGround: '#87905a', hemi: 1.15,
    sun: '#ffe6bd', sunIntensity: 2.7, sunEl: 0.8, tree: '#609440', night: 0, snow: 0, leaves: 0, snowCover: 0,
  },
  'm09': {
    skyTop: '#7aaedc', skyBottom: '#f6e6cf', ground: '#b4b768', hemiSky: '#eee8da', hemiGround: '#8c8a5c', hemi: 1.1,
    sun: '#ffe2b8', sunIntensity: 2.4, sunEl: 0.65, tree: '#9e9f3e', night: 0, snow: 0, leaves: 0.2, snowCover: 0,
  },
  'm10': {
    skyTop: '#86a8cf', skyBottom: '#f4dcc0', ground: '#c1a266', hemiSky: '#ece0d2', hemiGround: '#8b7457', hemi: 1.05,
    sun: '#ffd7a6', sunIntensity: 2.2, sunEl: 0.5, tree: '#cf7a32', night: 0, snow: 0, leaves: 1, snowCover: 0,
  },
  'm11': {
    skyTop: '#55678f', skyBottom: '#e8b893', ground: '#a69777', hemiSky: '#c9c3c6', hemiGround: '#6c6052', hemi: 0.9,
    sun: '#ffc48a', sunIntensity: 1.8, sunEl: 0.3, tree: '#b2552d', night: 0.35, snow: 0, leaves: 0.6, snowCover: 0,
  },
  'm12': {
    skyTop: '#22325a', skyBottom: '#8b9fc2', ground: '#dfe7ef', hemiSky: '#8ea0c4', hemiGround: '#6b7486', hemi: 0.85,
    sun: '#c9d6ff', sunIntensity: 1.0, sunEl: 0.35, tree: '#3d6a55', night: 0.8, snow: 1, leaves: 0, snowCover: 1,
  },
  fecho: {
    skyTop: '#0a1330', skyBottom: '#2f3f6e', ground: '#8e9bb0', hemiSky: '#4a5a8a', hemiGround: '#2b3140', hemi: 0.6,
    sun: '#a9bfff', sunIntensity: 0.55, sunEl: 0.6, tree: '#2f5446', night: 1, snow: 0.35, leaves: 0, snowCover: 1,
  },
};

export type Look = {
  skyTop: RGB;
  skyBottom: RGB;
  ground: RGB;
  hemiSky: RGB;
  hemiGround: RGB;
  hemi: number;
  sun: RGB;
  sunIntensity: number;
  sunEl: number;
  tree: RGB;
  night: number;
  snow: number;
  leaves: number;
  snowCover: number;
};

const toLook = (d: LookDef): Look => ({
  ...d,
  skyTop: hexToRgb(d.skyTop),
  skyBottom: hexToRgb(d.skyBottom),
  ground: hexToRgb(d.ground),
  hemiSky: hexToRgb(d.hemiSky),
  hemiGround: hexToRgb(d.hemiGround),
  sun: hexToRgb(d.sun),
  tree: hexToRgb(d.tree),
});

const mixRgb = (a: RGB, b: RGB, t: number): RGB => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

function mixLook(a: Look, b: Look, t: number): Look {
  return {
    skyTop: mixRgb(a.skyTop, b.skyTop, t),
    skyBottom: mixRgb(a.skyBottom, b.skyBottom, t),
    ground: mixRgb(a.ground, b.ground, t),
    hemiSky: mixRgb(a.hemiSky, b.hemiSky, t),
    hemiGround: mixRgb(a.hemiGround, b.hemiGround, t),
    hemi: lerp(a.hemi, b.hemi, t),
    sun: mixRgb(a.sun, b.sun, t),
    sunIntensity: lerp(a.sunIntensity, b.sunIntensity, t),
    sunEl: lerp(a.sunEl, b.sunEl, t),
    tree: mixRgb(a.tree, b.tree, t),
    night: lerp(a.night, b.night, t),
    snow: lerp(a.snow, b.snow, t),
    leaves: lerp(a.leaves, b.leaves, t),
    snowCover: lerp(a.snowCover, b.snowCover, t),
  };
}

const RESOLVED = TIMELINE.map((s) => toLook(LOOKS[s.id] ?? WINTER));
const BLEND_SECONDS = 2.2;

/** Visual do céu e da luz neste frame (mistura com a cena anterior no início de cada cena). */
export function lookAt(frame: number): Look {
  const scene = sceneAt(frame);
  const cur = RESOLVED[scene.index];
  if (scene.index === 0) return cur;
  const t = easeInOutSine(progress(frame, scene.start, scene.start + BLEND_SECONDS * FPS));
  return t >= 1 ? cur : mixLook(RESOLVED[scene.index - 1], cur, t);
}
