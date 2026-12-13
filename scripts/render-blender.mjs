// Render com o Blender: o cenário sai do Blender (EEVEE) e os cartões, legendas e créditos saem da página React
// por cima, com fundo transparente. O ffmpeg junta as duas camadas e o som.
//
//   npm run blender                                   → out/retro-<tema>.mp4 (vídeo completo; retomável)
//   npm run blender:rascunho -- --cena m04            → rascunho de abril, a meia resolução
//   npm run blender:rascunho -- --from 2446 --to 2820 → rascunho de um trecho
//   npm run blender:construir                         → só monta out/blender/retro.blend
//   npm run blender:fotogramas -- 2600,4700           → fotogramas soltos → out/blender/testes/ (rápido)
//   npm run blender:vegetacao                         → uma vez: árvores simplificadas (blender/assets/cache)
//
// Opções: --escala 50 (resolução em %), --amostras 16, --sem-construir (usa o .blend que já existe),
// --so-juntar (não renderiza nada: junta frames e legendas que já existem),
// --legendas-feitas (reaproveita as imagens de legendas que já existem; só servem se o texto não mudou).
//
// Pastas: out/blender/frames-<tema> (final, nunca reescreve um frame feito: para refazer, apague a pasta),
// out/blender/rascunho-<tema>/<de>-<ate>, out/blender/legendas-<tema> (camada da página).
// O Blender: variável BLENDER, ou o caminho habitual no macOS, ou `blender` no PATH.

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { ffmpeg, getFalas, mixAudio, mux, openPage, opcoes, root, startServer } from './video-comum.mjs';
import { CENA_JSON, exportarCena } from './exportar-cena.mjs';

/** A história deste ramo: dá o nome às pastas e ao vídeo. */
const TEMA = 'universo';

const MAC = '/Applications/Blender.app/Contents/MacOS/Blender';
const BLENDER = process.env.BLENDER ?? (existsSync(MAC) ? MAC : 'blender');
const { opt, flag } = opcoes();
const rascunho = flag('rascunho');
const BLEND = join(root, 'out/blender/retro.blend');

function correr(cmd, argv, { filtro } = {}) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, argv, { stdio: ['ignore', 'pipe', 'pipe'] });
    let resto = '';
    const linhas = (buf) => {
      resto += buf.toString();
      const ls = resto.split('\n');
      resto = ls.pop();
      for (const l of ls) filtro ? filtro(l) : console.log(l);
    };
    let erro = '';
    p.stdout.on('data', linhas);
    p.stderr.on('data', (b) => (erro += b.toString()));
    p.on('error', (e) => rej(new Error(`Não consegui correr o Blender (${cmd}): ${e.message}. Defina a variável BLENDER com o caminho.`)));
    p.on('close', (code) => (code === 0 ? res() : rej(new Error(`${cmd} saiu com ${code}\n${erro.slice(-2000)}`))));
  });
}

async function construir() {
  await exportarCena();
  console.log('Blender: a montar a cena…');
  await correr(BLENDER, ['-b', '--factory-startup', '-P', join(root, 'blender/construir.py'), '--', '--qualidade', rascunho ? 'rascunho' : 'final'], {
    filtro: (l) => {
      if (/^\s{2}\S|guardado|Error|Traceback|⚠/.test(l)) console.log(l);
    },
  });
}

async function renderBlender(from, to, pasta, { escala, amostras }) {
  const n = to - from;
  const t0 = Date.now();
  let feitos = 0;
  const extra = ['--pasta', pasta, ...(escala ? ['--escala', String(escala)] : []), ...(amostras ? ['--amostras', String(amostras)] : [])];
  if (rascunho) extra.push('--sobrescrever');
  await correr(BLENDER, ['-b', BLEND, '-P', join(root, 'blender/ajustar.py'), '-s', String(from), '-e', String(to - 1), '-a', '--', ...extra], {
    filtro: (l) => {
      if (/^render:|Error|Traceback/.test(l)) console.log(l);
      if (/Saved: |skipping existing frame/.test(l)) {
        feitos++;
        const el = (Date.now() - t0) / 1000;
        const eta = (el / feitos) * (n - feitos);
        process.stdout.write(`\r  ${feitos}/${n} frames · ${(el / feitos).toFixed(1)} s/frame · faltam ~${Math.ceil(eta / 60)} min   `);
      }
    },
  });
  process.stdout.write('\n');
}

async function renderLegendas(from, to, pasta) {
  mkdirSync(pasta, { recursive: true });
  const { server, url } = await startServer();
  const { browser, page, info } = await openPage(url, { query: 'camada=legendas', transparente: true });
  try {
    const t0 = Date.now();
    for (let f = from; f < to; f++) {
      const ficheiro = join(pasta, `${String(f).padStart(5, '0')}.png`);
      if (flag('legendas-feitas') && existsSync(ficheiro)) continue;
      await page.evaluate((x) => window.__retro.setFrame(x), f);
      const png = await page.screenshot({ type: 'png', omitBackground: true });
      writeFileSync(ficheiro, png);
      if ((f - from) % 120 === 0) process.stdout.write(`\r  legendas ${f - from}/${to - from} · ${((f - from + 1) / ((Date.now() - t0) / 1000)).toFixed(0)} fps   `);
    }
    process.stdout.write('\n');
    return { falas: await getFalas(page), info };
  } finally {
    await browser.close();
    await new Promise((r) => server.httpServer.close(r));
  }
}

async function fotogramas() {
  if (!existsSync(BLEND) || !flag('sem-construir')) await construir();
  const lista = String(process.argv.find((a) => /^\d+(,\d+)*$/.test(a)) ?? '')
    .split(',')
    .filter(Boolean);
  if (!lista.length) throw new Error('Diga que frames quer: npm run blender:fotogramas -- 1200,3400');
  const pasta = join(root, 'out/blender/testes');
  await correr(BLENDER, ['-b', BLEND, '-P', join(root, 'blender/testes.py'), '--', ...lista, '--escala', String(opt('escala', 50)), '--amostras', String(opt('amostras', 16)), '--pasta', pasta]);
  for (const f of lista) console.log(join(pasta, `f${String(f).padStart(5, '0')}.png`));
}

async function main() {
  if (flag('vegetacao')) return correr(BLENDER, ['-b', '--factory-startup', '-P', join(root, 'blender/preparar_vegetacao.py')]);
  if (flag('fotogramas')) return fotogramas();
  if (flag('so-construir')) return construir();
  if (!flag('sem-construir') && !flag('so-juntar')) await construir();
  const cena = JSON.parse(readFileSync(CENA_JSON, 'utf8'));
  let from = Number(opt('from', 0));
  let to = Math.min(Number(opt('to', cena.totalFrames)), cena.totalFrames);
  const cenaId = opt('cena');
  if (cenaId) {
    const c = cena.cenas.find((s) => s.id === cenaId);
    if (!c) throw new Error(`Cena desconhecida: ${cenaId} (${cena.cenas.map((s) => s.id).join(', ')})`);
    [from, to] = [c.inicio, c.fim];
  }
  const parcial = from > 0 || to < cena.totalFrames;
  const escala = Number(opt('escala', rascunho ? 50 : 100));
  const amostras = opt('amostras') ? Number(opt('amostras')) : undefined;
  const pastaFrames = rascunho ? join(root, `out/blender/rascunho-${TEMA}/${from}-${to}`) : join(root, `out/blender/frames-${TEMA}`);
  const pastaLegendas = join(root, `out/blender/legendas-${TEMA}`);
  const out = join(root, rascunho || parcial ? `out/rascunho-${TEMA}-${cenaId ?? `${from}-${to}`}.mp4` : `out/retro-${TEMA}.mp4`);

  if (!flag('so-juntar')) {
    console.log(`Blender: frames ${from}–${to - 1} (${to - from}) → ${pastaFrames}`);
    await renderBlender(from, to, pastaFrames, { escala, amostras });
  }
  console.log('Página: cartões e legendas…');
  const { falas } = await renderLegendas(from, to, pastaLegendas);

  console.log('ffmpeg: a juntar as camadas…');
  const video = out.replace(/\.mp4$/, '.tmp-video.mp4');
  const fps = cena.fps;
  await ffmpeg([
    '-framerate', String(fps), '-start_number', String(from), '-i', join(pastaFrames, '%05d.png'),
    '-framerate', String(fps), '-start_number', String(from), '-i', join(pastaLegendas, '%05d.png'),
    '-filter_complex', `[0:v]scale=${cena.largura}:${cena.altura}:flags=lanczos[c];[c][1:v]overlay=0:0:format=auto,format=yuv420p[v]`,
    '-map', '[v]', '-frames:v', String(to - from),
    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart',
    video,
  ]);
  const mix = await mixAudio(falas, cena.totalFrames / fps);
  if (mix) {
    await mux(video, mix, out, parcial ? { from: from / fps, dur: (to - from) / fps } : {});
    rmSync(video);
  } else {
    renameSync(video, out);
  }
  console.log(out);
}

main().catch((e) => {
  console.error(e.message ?? e);
  process.exit(1);
});
