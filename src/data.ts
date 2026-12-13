// Dados do Jira (src/data/entregas.json, de `npm run data`) prontos para animar: cada entrega cai no seu frame
// e, na cidade, vira um andar num lote do seu bairro.

import raw from './data/entregas.json';
import { seeded } from './anim';
import { DISTRICTS, DISTRICT_ORDER, FLOOR_HEIGHT, lotsOf, type DistrictId, type Lot } from './city/layout';
import { FPS, sceneByMonth } from './timeline';

export type Issue = {
  key: string;
  /** Data de resolução (AAAA-MM-DD). */
  date: string;
  /** Chave do projeto no Jira. */
  project: string;
  /** Lugar da história onde a entrega vive (o do seu grupo na configuração). */
  district: DistrictId;
  summary: string;
  assignee: string;
  /** Nome do épico-pai, se houver. */
  epic: string;
};

export type Month = {
  id: string;
  label: string;
  short: string;
  total: number;
  byProject: Record<string, number>;
  byDistrict: Partial<Record<DistrictId, number>>;
};

export const DATA = raw as unknown as {
  fonte: string;
  ano: number;
  /** Data da última entrega do export. */
  dataAte: string;
  total: number;
  responsaveis: { nome: string; entregas: number }[];
  byDistrict: Record<DistrictId, number>;
  months: Month[];
  issues: Issue[];
};

/** Frames que um andar demora a cair. */
export const FALL_FRAMES = 14;
/** Altura (m) de onde cada andar cai. */
export const FALL_HEIGHT = 11;

/** Janela de queda dentro da cena do mês (segundos). */
const DROP_LEAD = 1.4;
const DROP_TAIL = 2.6;

export type Drop = Issue & {
  month: number;
  /** frame em que começa a cair */
  dropFrame: number;
  /** frame em que assenta */
  landFrame: number;
  /** posição no bairro */
  x: number;
  z: number;
  /** altura da base do andar */
  y: number;
  level: number;
  /** variação de tom (0..1) */
  tint: number;
};

function pickLot(lots: Lot[], key: string, district: DistrictId): number {
  // Lotes perto do centro recebem mais andares: dá uma silhueta de cidade.
  const sharp = district === 'lugar6' ? 1.2 : 1.8;
  const weights = lots.map((l) => 1 / Math.pow(0.35 + l.r, sharp));
  const sum = weights.reduce((a, b) => a + b, 0);
  let t = seeded(key) * sum;
  for (let i = 0; i < lots.length; i++) {
    t -= weights[i];
    if (t <= 0) return i;
  }
  return lots.length - 1;
}

function buildDrops(): Drop[] {
  const lotsByDistrict = Object.fromEntries(DISTRICT_ORDER.map((d) => [d, lotsOf(DISTRICTS[d])])) as Record<DistrictId, Lot[]>;
  const heights = Object.fromEntries(DISTRICT_ORDER.map((d) => [d, lotsByDistrict[d].map(() => 0)])) as Record<DistrictId, number[]>;

  const drops: Drop[] = [];
  DATA.months.forEach((m, month) => {
    const scene = sceneByMonth(month);
    const inMonth = DATA.issues.filter((x) => x.date.startsWith(m.id));
    const windowFrames = (scene.seconds - DROP_LEAD - DROP_TAIL) * FPS;
    inMonth.forEach((issue, rank) => {
      const dropFrame = scene.start + Math.round(DROP_LEAD * FPS + ((rank + 0.5) / inMonth.length) * windowFrames);
      const lots = lotsByDistrict[issue.district];
      const lotIndex = pickLot(lots, issue.key, issue.district);
      const level = heights[issue.district][lotIndex]++;
      const lot = lots[lotIndex];
      drops.push({
        ...issue,
        month,
        dropFrame,
        landFrame: dropFrame + FALL_FRAMES,
        x: lot.x,
        z: lot.z,
        y: level * FLOOR_HEIGHT,
        level,
        tint: seeded(issue.key + ':tint'),
      });
    });
  });
  return drops;
}

export const DROPS = buildDrops();

/** Épicos do lugar 6 (a obra nova) com entregas no ano, os 7 com mais entregas primeiro. */
export const EPICOS_OBRA: string[] = (() => {
  const n = new Map<string, number>();
  for (const x of DATA.issues) if (x.district === 'lugar6' && x.epic) n.set(x.epic, (n.get(x.epic) ?? 0) + 1);
  return [...n].sort((a, b) => b[1] - a[1]).slice(0, 7).map(([nome]) => nome);
})();

export const DROPS_BY_DISTRICT = Object.fromEntries(
  DISTRICT_ORDER.map((d) => [d, DROPS.filter((x) => x.district === d)]),
) as Record<DistrictId, Drop[]>;

const LANDINGS = DROPS.map((d) => d.landFrame).sort((a, b) => a - b);

function countLE(sorted: number[], v: number) {
  let lo = 0;
  let hi = sorted.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (sorted[mid] <= v) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

/** Entregas já assentes neste frame (o ano todo). */
export const landedTotal = (frame: number) => countLE(LANDINGS, frame);

const LANDINGS_BY_MONTH = DATA.months.map((_, m) =>
  DROPS.filter((d) => d.month === m)
    .map((d) => d.landFrame)
    .sort((a, b) => a - b),
);

/** Entregas do mês já assentes neste frame. */
export const landedInMonth = (month: number, frame: number) => countLE(LANDINGS_BY_MONTH[month], frame);

const LANDINGS_BY_DISTRICT = Object.fromEntries(
  DISTRICT_ORDER.map((d) => [d, DROPS_BY_DISTRICT[d].map((x) => x.landFrame).sort((a, b) => a - b)]),
) as Record<DistrictId, number[]>;

export const landedInDistrict = (district: DistrictId, frame: number) => countLE(LANDINGS_BY_DISTRICT[district], frame);
