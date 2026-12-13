// O que a página precisa da configuração (retro.config.ts) e dos dados importados do Jira.

import cfg from '../retro.config';
import type { Grupo, Lugar, RetroConfig } from './config-tipos';
import raw from './data/entregas.json';

export const CONFIG: RetroConfig = cfg;
export const ANO = cfg.ano;

/** Ids internos dos seis lugares de cada história (o grupo do lugar N vive em `lugarN`). */
export type LugarId = 'lugar1' | 'lugar2' | 'lugar3' | 'lugar4' | 'lugar5' | 'lugar6';
export const LUGARES: LugarId[] = ['lugar1', 'lugar2', 'lugar3', 'lugar4', 'lugar5', 'lugar6'];
export const lugarId = (n: Lugar) => `lugar${n}` as LugarId;

const POR_LUGAR = new Map<LugarId, Grupo>(cfg.grupos.map((g) => [lugarId(g.lugar), g as Grupo]));

/** Grupo da configuração que vive neste lugar (ou nenhum). */
export const grupoDoLugar = (id: LugarId) => POR_LUGAR.get(id);
/** Cor neutra de um lugar sem grupo. */
export const COR_LIVRE = '#9aa3ad';
export const corDoLugar = (id: LugarId) => grupoDoLugar(id)?.cor ?? COR_LIVRE;
export const nomeDoLugar = (id: LugarId) => grupoDoLugar(id)?.nome ?? '';
export const nomeCurtoDoLugar = (id: LugarId) => {
  const g = grupoDoLugar(id);
  return g ? (g.curto ?? g.nome) : '';
};

/** "Retrospectiva 2026" e "Equipa Acme Digital", para o cabeçalho e a abertura. */
export const TITULO = `${cfg.titulo} ${cfg.ano}`;
export const EQUIPA = cfg.equipa;

/** Créditos finais: os da configuração ou, se vazios, os responsáveis do Jira por número de entregas. */
export const CREDITOS: string[] = cfg.creditos?.length ? cfg.creditos : raw.responsaveis.map((r) => r.nome);
