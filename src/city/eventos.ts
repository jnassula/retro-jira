// Momentos do ano que acontecem na cidade (frames absolutos).
// Lógica pura, partilhada pela pré-visualização three.js e por quem exporta a cena.

import { at } from '../timeline';

export { EPICOS_OBRA } from '../data';

export const TOWER = { w: 2.6, h: 9.6, cols: 4, rows: 15 };

export const EVENTOS = {
  /** Obra do lugar 6: arranque (laje e grua). */
  obraInicio: at('m06', 1.6),
  placaObra: [at('m06', 3), at('m06', 3.6)] as const,
  /** O portão da obra abre-se. */
  portao: at('m07', 3),
  /** Bandeiras dos épicos (a partir deste frame, uma a cada 9 frames). */
  bandeiras: at('m09', 2.2),
  /** Inauguração: holofotes e brilho, a grua sai e a vedação desce. */
  inauguracao: [at('m11', 4), at('m11', 6.5)] as const,
  gruaSai: [at('m11', 5), at('m11', 7)] as const,
  vedacaoSai: [at('m11', 5), at('m11', 6.5)] as const,
  /** Árvore de Natal. */
  natal: [at('m12', 0.6), at('m12', 1.6)] as const,
};
