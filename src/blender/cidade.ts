// A cidade para o Blender: planta, lotes, andares, árvores, eventos do ano e a câmara frame a frame, a partir da
// mesma lógica que a pré-visualização three.js (src/city/). Coordenadas no sistema do three.js (y = altura);
// o Blender converte para z-up.

import { CAMERA_FOV, cameraAt } from '../city/camera';
import { TREES } from '../city/cenario';
import { EVENTOS, TOWER } from '../city/eventos';
import { DISTRICTS, FLOOR_HEIGHT, holeCenter, LOT_SIZE, LOT_SPACING, lotsOf, OBRA_PORTAO, ROAD_WIDTH, ROADS, TRUCK_LOOP, XMAS_TREE, type DistrictId } from '../city/layout';
import { DROPS, FALL_FRAMES, FALL_HEIGHT } from '../data';
import { FPS, TOTAL_FRAMES } from '../timeline';

const r3 = (v: number) => Math.round(v * 1000) / 1000;

/** Onde fica cada lugar na planta: centro, grelha, edifício-ícone e lotes. */
export function geometriaDoBairro(id: DistrictId) {
  const d = DISTRICTS[id];
  return {
    centro: d.center,
    cols: d.cols,
    rows: d.rows,
    centroBuraco: holeCenter(d),
    lotes: lotsOf(d).map((l) => [r3(l.x), r3(l.z)]),
  };
}

/**
 * Frames de queda de cada andar. Os do lugar 6 que caíam antes de a laje da obra assentar (entregas antes de junho,
 * ou nos primeiros segundos de junho) caem em cascata logo a seguir, pela mesma ordem: nada fica num terreno que
 * ainda não existe. O contador do ecrã continua a contá-los no mês certo.
 */
function quedas() {
  const laje = EVENTOS.obraInicio + 45;
  const antes = DROPS.filter((d) => d.district === 'lugar6' && d.dropFrame < laje).length;
  const dur = Math.round(Math.min(4 * FPS, Math.max(FPS, antes * 2)));
  const cascata = antes ? DROPS.filter((d) => d.district === 'lugar6' && d.dropFrame < laje + dur) : [];
  const novo = new Map(cascata.map((d, i) => [d, laje + Math.round((i * dur) / cascata.length)]));
  return DROPS.map((d) => {
    const cai = novo.get(d) ?? d.dropFrame;
    return { d, cai, assenta: cai + FALL_FRAMES };
  });
}

export function exportarCidade() {
  const camera: number[][] = [];
  for (let f = 0; f < TOTAL_FRAMES; f++) {
    const c = cameraAt(f);
    camera.push([...c.position, ...c.target].map(r3));
  }
  return {
    planta: {
      lote: LOT_SIZE,
      espacamento: LOT_SPACING,
      andar: FLOOR_HEIGHT,
      quedaAltura: FALL_HEIGHT,
      estradaLargura: ROAD_WIDTH,
      estradas: ROADS,
      camioes: TRUCK_LOOP,
      portaoObra: OBRA_PORTAO,
      natal: XMAS_TREE,
    },
    /** Um andar por entrega: lote (x, z), altura da base (y), nível no prédio, quando cai e quando assenta. */
    andares: quedas().map(({ d, cai, assenta }) => ({
      chave: d.key,
      bairro: d.district,
      x: r3(d.x),
      z: r3(d.z),
      y: r3(d.y),
      nivel: d.level,
      cai,
      assenta,
      tom: r3(d.tint),
    })),
    /** x, z, escala, variação. */
    arvores: TREES.map((t) => [r3(t.x), r3(t.z), r3(t.s), r3(t.v)]),
    torre: TOWER,
    /** Frames dos eventos do ano (src/city/eventos.ts). */
    eventos: EVENTOS,
    /** Por frame: posição da câmara e alvo (x, y, z), de `cam` no roteiro ou do plano automático. */
    camera: { fov: CAMERA_FOV, frames: camera },
  };
}
