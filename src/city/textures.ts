// Texturas desenhadas em canvas: janelas dos prédios e placas com texto.
// Desenhar em canvas evita carregar fontes 3D e deixa o texto nítido.

import * as THREE from 'three';
import { seeded } from '../anim';

function canvasTexture(w: number, h: number, draw: (ctx: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d')!;
  draw(ctx);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

/** Fachada de um andar: 3 janelas. `albedo` escurece o vidro, `emissive` acende algumas à noite. */
export function windowTextures() {
  const W = 96;
  const H = 36;
  const win = (i: number) => ({ x: 10 + i * 28, y: 9, w: 20, h: 16 });
  const albedo = canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#c9cdd3';
    ctx.fillRect(0, H - 3, W, 3);
    for (let i = 0; i < 3; i++) {
      const r = win(i);
      ctx.fillStyle = '#5d6b7c';
      ctx.fillRect(r.x, r.y, r.w, r.h);
      ctx.fillStyle = '#8b9bad';
      ctx.fillRect(r.x, r.y, r.w, 4);
    }
  });
  const emissive = canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 3; i++) {
      const r = win(i);
      ctx.fillStyle = i === 1 ? '#ffd58a' : '#ffc46b';
      ctx.fillRect(r.x, r.y, r.w, r.h);
    }
  });
  return { albedo, emissive };
}

/** Placa com o nome de um bairro (ou outro texto curto). */
export function signTexture(text: string, color: string, opts: { sub?: string; width?: number } = {}) {
  const W = opts.width ?? 512;
  const H = opts.sub ? 160 : 128;
  return canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = '#101722';
    roundRect(ctx, 0, 0, W, H, 22);
    ctx.fill();
    ctx.fillStyle = color;
    ctx.fillRect(0, H - 12, W, 12);
    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    let size = 64;
    ctx.font = `700 ${size}px "Bricolage Grotesque Variable", sans-serif`;
    while (ctx.measureText(text).width > W - 48 && size > 24) {
      size -= 2;
      ctx.font = `700 ${size}px "Bricolage Grotesque Variable", sans-serif`;
    }
    ctx.fillText(text, W / 2, opts.sub ? 58 : H / 2 - 4);
    if (opts.sub) {
      ctx.font = `500 30px "Instrument Sans Variable", sans-serif`;
      ctx.fillStyle = '#c4ccd8';
      ctx.fillText(opts.sub, W / 2, 112);
    }
  });
}

/** Bandeira de épico concluído. */
export function flagTexture(text: string, color: string) {
  const W = 256;
  const H = 128;
  return canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = color;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(255,255,255,0.18)';
    ctx.fillRect(0, 0, W, 18);
    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    let size = 40;
    ctx.font = `700 ${size}px "Bricolage Grotesque Variable", sans-serif`;
    while (ctx.measureText(text).width > W - 24 && size > 18) {
      size -= 2;
      ctx.font = `700 ${size}px "Bricolage Grotesque Variable", sans-serif`;
    }
    ctx.fillText(text, W / 2, H / 2 + 6);
  });
}

/** Fachada da torre: grelha de janelas, todas acesas com brilho variável (determinístico). */
export function towerTexture(cols: number, rows: number) {
  const cell = 32;
  const W = cols * cell;
  const H = rows * cell;
  const albedo = canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = '#e9e7f7';
    ctx.fillRect(0, 0, W, H);
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        ctx.fillStyle = '#3c3f63';
        ctx.fillRect(c * cell + 6, r * cell + 7, cell - 12, cell - 12);
      }
  });
  const emissive = canvasTexture(W, H, (ctx) => {
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        const v = 0.55 + seeded(`tw${r}:${c}`) * 0.45;
        ctx.fillStyle = `rgb(${Math.round(255 * v)}, ${Math.round(214 * v)}, ${Math.round(140 * v)})`;
        ctx.fillRect(c * cell + 6, r * cell + 7, cell - 12, cell - 12);
      }
  });
  return { albedo, emissive };
}

function roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
