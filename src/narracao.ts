// Narração: quando cada fala entra e quanto tempo a sua legenda fica no ecrã.
// As durações vêm de src/data/narracao.json, gerado por `npm run narracao`.

import manifest from './data/narracao.json';
import type { Fala } from './roteiro';
import { FPS, TIMELINE, type TimedScene } from './timeline';

type Gerada = { texto: string; dur: number };
const GERADAS: Partial<Record<string, Gerada>> = manifest.falas;

/** A voz entra este tempo depois de a legenda começar a aparecer. */
const VOZ_ATRASO = 0.3;
/** A legenda fica este tempo depois de a voz acabar. */
const LEGENDA_CAUDA = 0.6;
/** Intervalo mínimo entre o fim de uma legenda e o início da seguinte. */
const INTERVALO = 0.45;
/** Primeira fala de uma cena, quando não tem `at`. */
const PRIMEIRA = 1.2;
/** Folga entre o fim da última legenda e o fim da cena. */
const FOLGA_FIM = 0.25;

/** O que a voz diz, com o tom, tal como é enviado ao gerador. */
export const textoFalado = (f: Fala) => `${f.tom ? `${f.tom} ` : ''}${f.fala ?? f.texto}`;

/** Chave estável de uma fala (FNV-1a de 32 bits): o ficheiro só muda quando o texto ou o tom mudam. */
export function chaveFala(f: Fala) {
  const s = textoFalado(f);
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return `${(h >>> 0).toString(16).padStart(8, '0')}${s.length.toString(16)}`;
}

export type FalaTempos = {
  fala: Fala;
  chave: string;
  /** Legenda: início e fim (s, relativos à cena). */
  de: number;
  ate: number;
  /** Quando a voz começa (s, relativo à cena). */
  voz: number;
  dur: number;
  /** false se ainda não há áudio gerado para este texto. */
  gerada: boolean;
};

function calcular(scene: TimedScene): FalaTempos[] {
  const items = scene.narracao.map((fala) => {
    const chave = chaveFala(fala);
    const g = GERADAS[chave];
    // Sem áudio gerado, estima ~14 caracteres por segundo.
    const dur = g?.dur ?? (fala.fala ?? fala.texto).length / 14;
    return { fala, chave, dur, gerada: !!g, span: VOZ_ATRASO + dur + LEGENDA_CAUDA, de: 0 };
  });
  // Para a frente: cada fala entra no seu `at` ou logo a seguir à anterior.
  let livre = 0;
  items.forEach((x, i) => {
    x.de = Math.max(x.fala.at ?? (i === 0 ? PRIMEIRA : 0), livre);
    livre = x.de + x.span + INTERVALO;
  });
  // Para trás: o que não couber até ao fim da cena recua, empurrando as anteriores.
  let limite = scene.seconds - FOLGA_FIM;
  for (let i = items.length - 1; i >= 0; i--) {
    const x = items[i];
    if (x.de + x.span > limite) x.de = limite - x.span;
    limite = x.de - INTERVALO;
  }
  return items.map(({ fala, chave, dur, gerada, span, de }) => ({ fala, chave, dur, gerada, de, ate: de + span, voz: de + VOZ_ATRASO }));
}

const CACHE = new Map(TIMELINE.map((s) => [s.id, calcular(s)]));

export const falasDaCena = (scene: TimedScene) => CACHE.get(scene.id) ?? [];

/**
 * Instante (s, relativo à cena) a uma fração da fala com esta marca.
 * Serve para a cidade reagir ao que a voz diz (ex.: a janela apaga-se em "apagou-se").
 */
export function momentoDaFala(sceneId: string, marca: string, fracao = 0) {
  const f = CACHE.get(sceneId)?.find((x) => x.fala.marca === marca);
  if (!f) throw new Error(`Fala com marca "${marca}" não existe em ${sceneId}`);
  return f.voz + f.dur * fracao;
}

/** Todas as falas com `marca`, para as histórias sincronizarem eventos com a voz: frames absolutos. */
export const MOMENTOS: Record<string, { cena: string; voz: number; fim: number }> = Object.fromEntries(
  TIMELINE.flatMap((s) =>
    falasDaCena(s)
      .filter((f) => f.fala.marca)
      .map((f) => [f.fala.marca!, { cena: s.id, voz: s.start + Math.round(f.voz * FPS), fim: s.start + Math.round((f.voz + f.dur) * FPS) }]),
  ),
);

export type FalaAgendada = {
  chave: string;
  /** Caminho relativo a public/. */
  ficheiro: string;
  /** Instante absoluto no vídeo (s). */
  inicio: number;
};

/** Agenda usada pelo render para misturar as falas com a música. */
export const NARRACAO_AUDIO: FalaAgendada[] = TIMELINE.flatMap((s) =>
  falasDaCena(s)
    .filter((f) => f.gerada)
    .map((f) => ({ chave: f.chave, ficheiro: `audio/narracao/${f.chave}.mp3`, inicio: s.start / FPS + f.voz })),
);

/** Falas sem áudio e falas que se sobrepõem ou não cabem na cena; o script de narração mostra-as. */
export function relatorioNarracao() {
  return TIMELINE.flatMap((s) =>
    falasDaCena(s).map((f, i, all) => ({
      cena: s.id,
      i,
      texto: f.fala.texto,
      falado: textoFalado(f.fala),
      chave: f.chave,
      gerada: f.gerada,
      de: f.de,
      ate: f.ate,
      dur: f.dur,
      problema:
        f.de < 0.2
          ? 'não cabe na cena'
          : i > 0 && f.de < all[i - 1].ate
            ? 'sobrepõe-se à anterior'
            : f.fala.at !== undefined && Math.abs(f.de - f.fala.at) > 0.05
              ? `entra aos ${f.de.toFixed(1)} s em vez de ${f.fala.at} s`
              : '',
    })),
  );
}
