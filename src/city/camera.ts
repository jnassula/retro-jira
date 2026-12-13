// Câmara da cidade: interpola os pontos de câmara do roteiro (`cam` de cada cena). Uma cena sem `cam` ganha
// um plano automático: a abertura e o fecho veem a cidade toda; cada mês orbita o bairro com mais entregas.

import { easeInOutSine, lerp, progress } from '../anim';
import { DATA } from '../data';
import type { CamKey } from '../roteiro';
import { FPS, TIMELINE, type TimedScene } from '../timeline';
import { DISTRICTS, type DistrictId } from './layout';

/** Campo de visão vertical (graus). */
export const CAMERA_FOV = 32;

type AbsKey = { frame: number; target: CamKey['target']; dist: number; az: number; el: number };

function resolveTarget(target: CamKey['target']): [number, number, number] {
  if (target === 'overview') return [0, 1, 1];
  if (Array.isArray(target)) return [target[0], 0.8, target[1]];
  const d = DISTRICTS[target];
  return [d.center[0], d.id === 'lugar2' ? 3.0 : 1.2, d.center[1]];
}

/** Plano automático de uma cena sem `cam`. */
function camPadrao(scene: TimedScene): CamKey[] {
  const fim = scene.seconds;
  if (scene.month === undefined) {
    return scene.id === 'abertura'
      ? [
          { t: 0, target: 'overview', dist: 95, az: 0.2, el: 1.05 },
          { t: fim, target: 'overview', dist: 66, az: 0.62, el: 0.62 },
        ]
      : [
          { t: 0, target: 'overview', dist: 60, az: 2.2, el: 0.5 },
          { t: fim, target: 'overview', dist: 90, az: 0.9, el: 0.85 },
        ];
  }
  const m = DATA.months[scene.month];
  const top = (Object.entries(m.byDistrict).sort((a, b) => (b[1] ?? 0) - (a[1] ?? 0))[0]?.[0] ?? 'lugar2') as DistrictId;
  // Em junho começa a obra do lugar 6: é lá que a câmara vai.
  const alvo: DistrictId = scene.month === 5 ? 'lugar6' : top;
  const az = 0.35 + ((scene.month * 0.47) % 1.1);
  return [
    { t: 1.5, target: alvo, dist: 29, az, el: 0.52 },
    { t: fim, target: alvo, dist: 25, az: az + 0.28, el: 0.46 },
  ];
}

const KEYS: AbsKey[] = TIMELINE.flatMap((scene) =>
  (scene.cam?.length ? scene.cam : camPadrao(scene)).map((k) => ({
    frame: scene.start + Math.round(k.t * FPS),
    target: k.target,
    dist: k.dist ?? 30,
    az: k.az ?? 0.6,
    el: k.el ?? 0.5,
  })),
).sort((a, b) => a.frame - b.frame);

export function cameraAt(frame: number) {
  let i = 0;
  while (i < KEYS.length - 1 && KEYS[i + 1].frame <= frame) i++;
  const a = KEYS[i];
  const b = KEYS[Math.min(i + 1, KEYS.length - 1)];
  const t = a === b ? 0 : easeInOutSine(progress(frame, a.frame, b.frame));
  const ta = resolveTarget(a.target);
  const tb = resolveTarget(b.target);
  const tx = lerp(ta[0], tb[0], t);
  const ty = lerp(ta[1], tb[1], t);
  const tz = lerp(ta[2], tb[2], t);
  const dist = lerp(a.dist, b.dist, t);
  const az = lerp(a.az, b.az, t);
  const el = lerp(a.el, b.el, t);
  const ce = Math.cos(el);
  return {
    position: [tx + dist * ce * Math.sin(az), ty + dist * Math.sin(el), tz + dist * ce * Math.cos(az)] as const,
    target: [tx, ty, tz] as const,
  };
}
