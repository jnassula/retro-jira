// Planta da cidade. Unidades em metros "de maquete"; o eixo Y é a altura.
// A câmara geral olha de sudeste (+x, +z) para noroeste, por isso a obra do lugar 6 (z positivo) fica à frente.

import { corDoLugar, LUGARES, nomeDoLugar, type LugarId } from '../config';

export type DistrictId = LugarId;

export type District = {
  id: DistrictId;
  name: string;
  /** Cor principal do bairro (edifício-ícone e placas): a do grupo da configuração. */
  color: string;
  /** Centro do bairro no plano XZ. */
  center: [number, number];
  cols: number;
  rows: number;
  /** Lotes centrais reservados ao edifício-ícone (colunas x linhas). */
  hole: [number, number];
  /** Lotes extra a deixar livres (avenidas, praças). c = coluna, r = linha (linha 0 = norte). */
  skip?: (c: number, r: number) => boolean;
};

export const LOT_SPACING = 1.6;
export const LOT_SIZE = 1.15;
export const FLOOR_HEIGHT = 0.42;

// Os seis lugares da cidade. O nome e a cor vêm do grupo da configuração que vive em cada um.
//   lugar1: armazém e camiões · lugar2: torre ao centro · lugar3: central com chaminés
//   lugar4: data center · lugar5: mercado · lugar6: obra nova a norte, que começa em junho
const PLANTA: Record<DistrictId, Omit<District, 'id' | 'name' | 'color'>> = {
  lugar1: { center: [-17, 0.5], cols: 7, rows: 6, hole: [3, 2] },
  // Avenida a sul da torre.
  lugar2: { center: [0, -1], cols: 6, rows: 6, hole: [2, 2], skip: (c, r) => (c === 2 || c === 3) && r >= 4 },
  lugar3: { center: [17, 0.5], cols: 5, rows: 5, hole: [3, 3] },
  lugar4: { center: [-17, -16], cols: 5, rows: 5, hole: [3, 3] },
  lugar5: { center: [17, -16], cols: 5, rows: 5, hole: [3, 3] },
  // Praça de entrada a norte, onde fica o portão da obra.
  lugar6: { center: [0, 16.5], cols: 8, rows: 6, hole: [0, 0], skip: (c, r) => (c === 3 || c === 4) && r <= 1 },
};

export const DISTRICT_ORDER: DistrictId[] = LUGARES;

export const DISTRICTS = Object.fromEntries(
  DISTRICT_ORDER.map((id) => [id, { id, name: nomeDoLugar(id), color: corDoLugar(id), ...PLANTA[id] }]),
) as Record<DistrictId, District>;

export type Lot = { x: number; z: number; /** distância normalizada ao centro (0..1) */ r: number };

/** Lotes de um bairro, sem os do buraco central. */
export function lotsOf(d: District): Lot[] {
  const lots: Lot[] = [];
  const [cx, cz] = d.center;
  const w = (d.cols - 1) * LOT_SPACING;
  const h = (d.rows - 1) * LOT_SPACING;
  const holeC0 = Math.floor((d.cols - d.hole[0]) / 2);
  const holeR0 = Math.floor((d.rows - d.hole[1]) / 2);
  const maxR = Math.hypot(w / 2, h / 2);
  for (let r = 0; r < d.rows; r++) {
    for (let c = 0; c < d.cols; c++) {
      const inHole = c >= holeC0 && c < holeC0 + d.hole[0] && r >= holeR0 && r < holeR0 + d.hole[1];
      if (inHole || d.skip?.(c, r)) continue;
      const x = cx - w / 2 + c * LOT_SPACING;
      const z = cz - h / 2 + r * LOT_SPACING;
      lots.push({ x, z, r: Math.hypot(x - cx, z - cz) / maxR });
    }
  }
  return lots;
}

/** Centro do buraco (onde fica o edifício-ícone). Para bairros com buraco ímpar/par, alinha à grelha. */
export function holeCenter(d: District): [number, number] {
  const [cx, cz] = d.center;
  const w = (d.cols - 1) * LOT_SPACING;
  const h = (d.rows - 1) * LOT_SPACING;
  const holeC0 = Math.floor((d.cols - d.hole[0]) / 2);
  const holeR0 = Math.floor((d.rows - d.hole[1]) / 2);
  const x = cx - w / 2 + (holeC0 + (d.hole[0] - 1) / 2) * LOT_SPACING;
  const z = cz - h / 2 + (holeR0 + (d.hole[1] - 1) / 2) * LOT_SPACING;
  return [x, z];
}

// Estradas: [x1, z1, x2, z2], largura fixa.
export const ROAD_WIDTH = 1.5;
export const ROADS: [number, number, number, number][] = [
  [-7.5, -30, -7.5, 30],
  [7.5, -30, 7.5, 30],
  [-34, -8.5, 34, -8.5],
  [-34, 9, 34, 9],
  [-28, -8.5, -28, 9],
  [28, -8.5, 28, 9],
];

// Ciclo dos camiões do lugar 1 (retângulo de estradas à volta do bairro).
export const TRUCK_LOOP: [number, number][] = [
  [-28, -8.5],
  [-7.5, -8.5],
  [-7.5, 9],
  [-28, 9],
];

/** Portão da obra do lugar 6, virado para a estrada. */
export const OBRA_PORTAO: [number, number] = [0, 10.9];

// Parque com a árvore de Natal (célula vazia a norte da torre).
export const XMAS_TREE: [number, number] = [0, -18];
