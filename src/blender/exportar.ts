// O que o Blender precisa para montar e animar a história (out/blender/cena.json, por `npm run cena`):
// as cenas, uma entrega por frame em que o contador do ecrã a conta, os seis lugares com o nome e a cor do seu
// grupo, e os momentos ligados à narração. Nesta história (a cidade), a planta, os andares, os eventos e a câmara
// vêm já calculados do TypeScript (src/blender/cidade.ts), os mesmos da pré-visualização three.js.

import { ANO, CONFIG, corDoLugar, grupoDoLugar, LUGARES, nomeCurtoDoLugar, nomeDoLugar } from '../config';
import { DATA, DROPS, EPICOS_OBRA } from '../data';
import { MOMENTOS } from '../narracao';
import { FPS, HEIGHT, TIMELINE, TOTAL_FRAMES, WIDTH } from '../timeline';
import { exportarCidade, geometriaDoBairro } from './cidade';

export function exportarCena() {
  return {
    fps: FPS,
    largura: WIDTH,
    altura: HEIGHT,
    totalFrames: TOTAL_FRAMES,
    total: DATA.total,
    ano: ANO,
    textos: { titulo: CONFIG.titulo, equipa: CONFIG.equipa },
    /** Cenas por ordem: 'abertura', 'm01' … 'm12', 'fecho'. `segundos` é a duração no roteiro. */
    cenas: TIMELINE.map((s) => ({ id: s.id, inicio: s.start, fim: s.end, mes: s.month ?? null, segundos: s.seconds })),
    /** Entregas por mês. */
    porMes: DATA.months.map((m) => m.total),
    /** Os seis lugares; `temGrupo` é falso se a configuração não pôs nenhum grupo nesse lugar. */
    bairros: LUGARES.map((id) => ({
      id,
      nome: nomeDoLugar(id),
      curto: nomeCurtoDoLugar(id),
      cor: corDoLugar(id),
      temGrupo: !!grupoDoLugar(id),
      total: DATA.byDistrict[id] ?? 0,
      ...geometriaDoBairro(id),
    })),
    /** Uma por entrega, por ordem: `frame` é quando o contador do ecrã a conta. */
    entregas: DROPS.map((d) => ({ chave: d.key, bairro: d.district, frame: d.landFrame })),
    /** Épicos do lugar 6 com entregas (até 7), para bandeiras, letreiros, etc. */
    epicosObra: EPICOS_OBRA,
    /** Falas com `marca` no roteiro: frame em que a voz começa e acaba. */
    momentos: MOMENTOS,
    ...exportarCidade(),
  };
}
