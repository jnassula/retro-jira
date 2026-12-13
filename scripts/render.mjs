// Render do vídeo, frame a frame: Vite serve a página, o Puppeteer captura cada frame
// e o ffmpeg junta tudo num MP4.
//
//   npm run render                      → out/retro.mp4 (vídeo completo, com som)
//   npm run render -- --from 900 --to 1500 --step 2   → rascunho de um trecho, com o som desse trecho
//   npm run still -- 450,1200,3000      → out/stills/frame-XXXX.png
//   npm run audio                       → refaz só o som sobre out/retro-video.mp4 (segundos, sem render)
//
// Som: public/audio/trilha.mp3 (música) + public/audio/narracao/*.mp3 (falas, `npm run narracao`).
// A música baixa por baixo da voz (sidechain) e volta a subir nas pausas.

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import puppeteer from 'puppeteer';
import { getFalas, mixAudio, mux, root, startServer } from './video-comum.mjs';
const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : def;
};
const stillArg = opt('still');
const isStill = args.includes('--still');
const audioOnly = args.includes('--audio');

async function openPage(url) {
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
  await page.goto(`${url}?render=1`, { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.__retro && window.__retro.ready', { timeout: 60_000 });
  const info = await page.evaluate(() => ({
    fps: window.__retro.fps,
    totalFrames: window.__retro.totalFrames,
    gl: (() => {
      const c = document.querySelector('canvas');
      const gl = c?.getContext('webgl2');
      const ext = gl?.getExtension('WEBGL_debug_renderer_info');
      return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'desconhecido';
    })(),
  }));
  console.log(`WebGL: ${info.gl}`);
  // Aquece: o primeiro frame compila shaders e sombras.
  await page.evaluate(() => window.__retro.setFrame(0));
  await page.evaluate(() => window.__retro.setFrame(1));
  return { browser, page, info };
}

const capture = (page, frame) =>
  page.evaluate((f) => window.__retro.setFrame(f), frame).then(() => page.screenshot({ type: 'png', captureBeyondViewport: false }));

async function main() {
  const { server, url } = await startServer();
  const { browser, page, info } = await openPage(url);
  try {
    if (isStill) {
      const frames = String(stillArg ?? '0')
        .split(',')
        .map((x) => Number(x.trim()))
        .filter((x) => Number.isFinite(x));
      const dir = join(root, 'out/stills');
      mkdirSync(dir, { recursive: true });
      for (const f of frames) {
        const png = await capture(page, f);
        const file = join(dir, `frame-${String(f).padStart(5, '0')}.png`);
        writeFileSync(file, png);
        console.log(file);
      }
      return;
    }

    const seconds = info.totalFrames / info.fps;
    const finalOut = join(root, opt('out', 'out/retro.mp4'));
    const fullVideo = finalOut.replace(/\.mp4$/, '-video.mp4');

    if (audioOnly) {
      if (!existsSync(fullVideo)) throw new Error(`Falta ${fullVideo}: corra primeiro npm run render.`);
      const mix = await mixAudio(await getFalas(page), seconds);
      if (!mix) throw new Error('Não há música nem narração para misturar.');
      await mux(fullVideo, mix, finalOut);
      console.log(finalOut);
      return;
    }

    const from = Number(opt('from', 0));
    const to = Math.min(Number(opt('to', info.totalFrames)), info.totalFrames);
    const step = Math.max(1, Number(opt('step', 1)));
    const partial = from > 0 || to < info.totalFrames || step > 1;
    const out = partial ? join(root, opt('out', `out/rascunho-${from}-${to}.mp4`)) : finalOut;
    // Primeiro só a imagem; o som entra no fim, para se poder refazer sem novo render.
    const videoOnly = partial ? out.replace(/\.mp4$/, '.tmp-video.mp4') : fullVideo;
    mkdirSync(dirname(out), { recursive: true });

    const ff = spawn(
      'ffmpeg',
      [
        '-y',
        '-loglevel', 'error',
        '-f', 'image2pipe',
        '-framerate', String(info.fps / step),
        '-i', '-',
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-crf', '18',
        '-preset', 'medium',
        '-movflags', '+faststart',
        videoOnly,
      ],
      { stdio: ['pipe', 'inherit', 'inherit'] },
    );
    const done = new Promise((res, rej) => ff.on('close', (code) => (code === 0 ? res() : rej(new Error(`ffmpeg saiu com ${code}`)))));

    const t0 = Date.now();
    const total = Math.ceil((to - from) / step);
    let n = 0;
    for (let f = from; f < to; f += step) {
      const png = await capture(page, f);
      if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r));
      n++;
      if (n % 60 === 0 || n === total) {
        const el = (Date.now() - t0) / 1000;
        const eta = (el / n) * (total - n);
        process.stdout.write(`\r${n}/${total} frames · ${(n / el).toFixed(1)} fps · faltam ~${Math.ceil(eta / 60)} min   `);
      }
    }
    ff.stdin.end();
    await done;

    const mix = await mixAudio(await getFalas(page), seconds);
    if (mix) {
      await mux(videoOnly, mix, out, partial ? { from: from / info.fps, dur: (to - from) / info.fps } : {});
      if (partial) rmSync(videoOnly);
    } else {
      renameSync(videoOnly, out);
    }
    console.log(`\n${out}${mix ? ' (com som)' : ''}`);
  } finally {
    await browser.close();
    await new Promise((r) => server.httpServer.close(r));
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
