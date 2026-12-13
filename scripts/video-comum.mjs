// Partes comuns aos renders (three.js e Blender): servidor da página, ffmpeg e mistura do som.

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer';
import { build, preview } from 'vite';

export const root = join(dirname(fileURLToPath(import.meta.url)), '..');

export function opcoes(args = process.argv.slice(2)) {
  return {
    opt: (name, def) => {
      const i = args.indexOf(`--${name}`);
      return i >= 0 ? args[i + 1] : def;
    },
    flag: (name) => args.includes(`--${name}`),
  };
}

export async function startServer() {
  await build({ root, logLevel: 'warn' });
  const server = await preview({ root, preview: { port: 5274, strictPort: false }, logLevel: 'warn' });
  const url = server.resolvedUrls?.local?.[0] ?? 'http://localhost:5274/';
  return { server, url };
}

/** Abre a página em modo render. `query` acrescenta parâmetros (ex.: camada=legendas). */
export async function openPage(url, { query = '', transparente = false } = {}) {
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'],
    defaultViewport: { width: 1920, height: 1080, deviceScaleFactor: 1 },
  });
  const page = await browser.newPage();
  page.on('console', (m) => {
    if (m.type() === 'error') console.error('[página]', m.text());
  });
  page.on('pageerror', (e) => console.error('[página]', e.message));
  if (transparente) {
    const cdp = await page.createCDPSession();
    await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  }
  await page.goto(`${url}?render=1${query ? `&${query}` : ''}`, { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.__retro && window.__retro.ready', { timeout: 60_000 });
  await page.evaluate(() => document.fonts.ready);
  const info = await page.evaluate(() => ({ fps: window.__retro.fps, totalFrames: window.__retro.totalFrames }));
  await page.evaluate(() => window.__retro.setFrame(0));
  return { browser, page, info };
}

export const getFalas = (page) => page.evaluate(() => window.__retro.narracao ?? []);

export function ffmpeg(argv) {
  return new Promise((res, rej) => {
    const p = spawn('ffmpeg', ['-y', '-loglevel', 'error', ...argv], { stdio: ['ignore', 'inherit', 'inherit'] });
    p.on('close', (code) => (code === 0 ? res() : rej(new Error(`ffmpeg saiu com ${code}`))));
  });
}

/** Mistura a música e as falas num só ficheiro com a duração do vídeo. Devolve null se não houver som. */
export async function mixAudio(falas, seconds) {
  const music = join(root, 'public/audio/trilha.mp3');
  const hasMusic = existsSync(music);
  if (!hasMusic && falas.length === 0) return null;

  const inputs = [];
  const graph = [];
  const fmt = 'aformat=sample_rates=44100:channel_layouts=stereo';
  if (hasMusic) {
    inputs.push('-i', music);
    // A música acaba com o vídeo, a desvanecer nos últimos 3 s (o roteiro pode ser mais curto do que ela).
    graph.push(`[0:a]${fmt},apad,atrim=0:${seconds},afade=t=out:st=${Math.max(0, seconds - 3).toFixed(2)}:d=3[mus]`);
  }
  const base = hasMusic ? 1 : 0;
  falas.forEach((f, i) => {
    inputs.push('-i', join(root, 'public', f.ficheiro));
    graph.push(`[${base + i}:a]${fmt},adelay=${Math.round(f.inicio * 1000)}:all=1[f${i}]`);
  });
  if (falas.length) {
    graph.push(`${falas.map((_, i) => `[f${i}]`).join('')}amix=inputs=${falas.length}:normalize=0,apad,atrim=0:${seconds}[voz]`);
  }
  if (hasMusic && falas.length) {
    // Ducking: a voz comprime a música ~10 dB enquanto fala.
    graph.push('[voz]asplit=2[sc][vz]');
    graph.push('[mus][sc]sidechaincompress=threshold=0.04:ratio=4:attack=40:release=550:knee=4[musd]');
    graph.push('[musd][vz]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95:level=false[out]');
  } else {
    graph.push(`[${hasMusic ? 'mus' : 'voz'}]anull[out]`);
  }

  const out = join(root, 'out/audio/mix.m4a');
  mkdirSync(dirname(out), { recursive: true });
  await ffmpeg([...inputs, '-filter_complex', graph.join(';'), '-map', '[out]', '-c:a', 'aac', '-b:a', '256k', out]);
  return out;
}

/** Junta o vídeo (sem som) com a mistura; `from`/`dur` recortam o som para um rascunho. */
export function mux(video, mix, out, { from = 0, dur } = {}) {
  return ffmpeg([
    '-i', video,
    ...(from ? ['-ss', String(from)] : []),
    ...(dur ? ['-t', String(dur)] : []),
    '-i', mix,
    '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
    '-shortest', '-movflags', '+faststart',
    out,
  ]);
}
