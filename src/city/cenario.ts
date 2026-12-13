// Árvores à volta dos bairros. Lógica pura, partilhada pela versão three.js e pelo Blender.

import { seeded } from '../anim';
import { DISTRICTS, DISTRICT_ORDER, LOT_SPACING, ROAD_WIDTH, ROADS, XMAS_TREE } from './layout';

function onRoad(x: number, z: number) {
  return ROADS.some(([x1, z1, x2, z2]) => {
    if (x1 === x2) return Math.abs(x - x1) < ROAD_WIDTH && z >= Math.min(z1, z2) - 1 && z <= Math.max(z1, z2) + 1;
    return Math.abs(z - z1) < ROAD_WIDTH && x >= Math.min(x1, x2) - 1 && x <= Math.max(x1, x2) + 1;
  });
}

function inDistrict(x: number, z: number) {
  return DISTRICT_ORDER.some((id) => {
    const d = DISTRICTS[id];
    const hw = (d.cols * LOT_SPACING) / 2 + 1.6;
    const hh = (d.rows * LOT_SPACING) / 2 + 2.2;
    return Math.abs(x - d.center[0]) < hw && Math.abs(z - d.center[1]) < hh;
  });
}

/** x, z, escala (s) e variação (v, 0..1). */
export const TREES = (() => {
  const out: { x: number; z: number; s: number; v: number }[] = [];
  for (let gx = -40; gx <= 40; gx += 2.6) {
    for (let gz = -34; gz <= 36; gz += 2.6) {
      const k = `${gx}:${gz}`;
      const x = gx + (seeded(k + 'x') - 0.5) * 2;
      const z = gz + (seeded(k + 'z') - 0.5) * 2;
      if (seeded(k) < 0.42) continue;
      if (onRoad(x, z) || inDistrict(x, z)) continue;
      if (Math.hypot(x - XMAS_TREE[0], z - XMAS_TREE[1]) < 3) continue;
      // Avenida livre da torre até ao portão da obra.
      if (x > -3.5 && x < 9 && z > 3 && z < 12.5) continue;
      out.push({ x, z, s: 0.7 + seeded(k + 's') * 0.7, v: seeded(k + 'v') });
    }
  }
  return out;
})();
