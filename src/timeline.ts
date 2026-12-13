// Linha do tempo: converte as durações do roteiro em frames absolutos.

import { SCENES, type SceneDef } from './roteiro';

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export type TimedScene = SceneDef & {
  index: number;
  start: number; // primeiro frame
  end: number; // primeiro frame da cena seguinte
  frames: number;
};

// A estrutura é fixa (as histórias contam com ela): abertura, um mês por cena e fecho.
const IDS = ['abertura', ...Array.from({ length: 12 }, (_, i) => `m${String(i + 1).padStart(2, '0')}`), 'fecho'];
{
  const ids = SCENES.map((s) => s.id).join(', ');
  if (ids !== IDS.join(', ')) throw new Error(`src/roteiro.ts: as cenas têm de ser ${IDS.join(', ')} (por esta ordem). Estão: ${ids}`);
  SCENES.forEach((s, i) => {
    if (i >= 1 && i <= 12 && s.month !== i - 1) throw new Error(`src/roteiro.ts: a cena ${s.id} precisa de month: ${i - 1}.`);
  });
}

let cursor = 0;
export const TIMELINE: TimedScene[] = SCENES.map((s, index) => {
  const frames = Math.round(s.seconds * FPS);
  const scene = { ...s, index, start: cursor, end: cursor + frames, frames };
  cursor += frames;
  return scene;
});

export const TOTAL_FRAMES = cursor;

export function sceneAt(frame: number): TimedScene {
  for (const s of TIMELINE) if (frame < s.end) return s;
  return TIMELINE[TIMELINE.length - 1];
}

export function sceneById(id: string): TimedScene {
  const s = TIMELINE.find((x) => x.id === id);
  if (!s) throw new Error(`Cena desconhecida: ${id}`);
  return s;
}

export function sceneByMonth(month: number): TimedScene {
  const s = TIMELINE.find((x) => x.month === month);
  if (!s) throw new Error(`Mês sem cena: ${month}`);
  return s;
}

/** Frame absoluto de um instante (s) dentro de uma cena. */
export const at = (sceneId: string, seconds: number) => sceneById(sceneId).start + Math.round(seconds * FPS);

/** Segundos decorridos dentro da cena atual. */
export const localSeconds = (frame: number, scene: TimedScene) => (frame - scene.start) / FPS;

export const formatTime = (frame: number) => {
  const s = frame / FPS;
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  return `${m}:${r.toFixed(2).padStart(5, '0')}`;
};
