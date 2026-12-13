// Gera a narração: um ficheiro por fala do roteiro, com a voz de `voz` em retro.config.ts.
//
//   npm run narracao              → só gera as falas novas ou alteradas, depois mostra os tempos
//   npm run narracao -- --force   → gera todas de novo
//
// Motores:
//   say         voz do macOS, grátis e sem conta (para rascunhos). `say -v '?'` lista as vozes; Joana = pt-PT.
//   elevenlabs  API da ElevenLabs, com a chave em ELEVENLABS_API_KEY (`voz` = voice_id; `modelo` por omissão
//               eleven_multilingual_v2; com eleven_v3 as etiquetas de tom, como [excited], também funcionam).
//   higgsfield  CLI `higgsfield` já autenticado (`voz` = id da voz; modelo por omissão elevenlabs_v4).
// `prefixo` (elevenlabs e higgsfield) vai no início de cada fala, como "[European Portuguese accent]".
//
// Cada fala é cortada nos silêncios das pontas e normalizada a -16 LUFS.
// Saída: public/audio/narracao/<chave>.mp3 e src/data/narracao.json (texto e duração por chave),
// que src/narracao.ts usa para pôr cada legenda exatamente por cima da sua voz.

import { execFile } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { createServer } from 'vite';

const run = promisify(execFile);
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const force = process.argv.includes('--force');
const LUFS = -16;

const outDir = join(root, 'public/audio/narracao');
const manifestFile = join(root, 'src/data/narracao.json');
mkdirSync(outDir, { recursive: true });

/** Carrega a configuração e src/narracao.ts (que lê o roteiro e o manifesto atuais). */
async function carregar() {
  const vite = await createServer({ root, logLevel: 'error', server: { middlewareMode: true }, appType: 'custom' });
  try {
    const cfg = (await vite.ssrLoadModule('/retro.config.ts')).default;
    const narracao = await vite.ssrLoadModule('/src/narracao.ts');
    return { voz: cfg.voz, relatorioNarracao: narracao.relatorioNarracao };
  } finally {
    await vite.close();
  }
}

const semEtiquetas = (t) => t.replace(/\[[^\]]*\]\s*/g, '').trim();

/* ---------- Motores: cada um escreve o áudio bruto em `raw` ---------- */

async function say(voz, texto, raw) {
  const aiff = `${raw}.aiff`;
  const args = ['-o', aiff];
  if (voz.voz) args.push('-v', voz.voz);
  if (voz.velocidade) args.push('-r', String(voz.velocidade));
  await run('say', [...args, semEtiquetas(texto)]);
  await ffmpeg('-y', '-loglevel', 'error', '-i', aiff, raw);
  rmSync(aiff);
}

async function elevenlabs(voz, texto, raw) {
  const chave = process.env.ELEVENLABS_API_KEY;
  if (!chave) throw new Error('Falta a chave: ELEVENLABS_API_KEY=... npm run narracao');
  const modelo = voz.modelo ?? 'eleven_multilingual_v2';
  // Só o v3 entende etiquetas como [excited]; nos outros seriam lidas em voz alta.
  const corpo = modelo === 'eleven_v3' ? `${voz.prefixo ? `${voz.prefixo} ` : ''}${texto}` : semEtiquetas(texto);
  const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voz.voz)}?output_format=mp3_44100_128`, {
    method: 'POST',
    headers: { 'xi-api-key': chave, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
    body: JSON.stringify({ text: corpo, model_id: modelo }),
  });
  if (!res.ok) throw new Error(`ElevenLabs respondeu ${res.status}: ${(await res.text()).slice(0, 300)}`);
  writeFileSync(raw, Buffer.from(await res.arrayBuffer()));
}

async function higgsfield(voz, texto, raw) {
  const modelo = voz.modelo ?? 'elevenlabs_v4';
  const dialogue = JSON.stringify([{ text: `${voz.prefixo ? `${voz.prefixo} ` : ''}${texto}`, voice_id: voz.voz, voice_type: 'preset' }]);
  const p = run('higgsfield', ['generate', 'create', modelo, '--dialogue', dialogue, '--wait', '--json'], {
    maxBuffer: 16 * 1024 * 1024,
    timeout: 5 * 60_000,
  });
  // Sem --prompt, o CLI tenta ler o texto do stdin: fechá-lo evita que fique à espera para sempre.
  p.child.stdin.end();
  const { stdout } = await p;
  const job = [JSON.parse(stdout)].flat()[0];
  if (job.status !== 'completed' || !job.result_url) throw new Error(`estado ${job.status}`);
  const res = await fetch(job.result_url);
  if (!res.ok) throw new Error(`Download falhou: ${res.status} ${job.result_url}`);
  writeFileSync(raw, Buffer.from(await res.arrayBuffer()));
}

const MOTORES = { say, elevenlabs, higgsfield };
const PARALELO = { say: 4, elevenlabs: 2, higgsfield: 4 };

async function gerar(voz, texto, raw, tentativa = 1) {
  try {
    await MOTORES[voz.motor](voz, texto, raw);
  } catch (e) {
    if (tentativa < 3 && !/Falta a chave|401|403/.test(e.message)) return gerar(voz, texto, raw, tentativa + 1);
    throw new Error(`A geração falhou para: ${texto}\n  ${e.message}`);
  }
}

/* ---------- Áudio ---------- */

const ffmpeg = (...args) => run('ffmpeg', ['-hide_banner', '-nostats', ...args], { maxBuffer: 16 * 1024 * 1024 });

/** Corta os silêncios das pontas, normaliza e grava o mp3 final. Devolve a duração (s). */
async function preparar(raw, file) {
  const trim =
    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,' +
    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse';
  // Mede a loudness depois do corte e aplica o ganho que falta para LUFS.
  const { stderr } = await ffmpeg('-i', raw, '-af', `${trim},ebur128=framelog=quiet`, '-f', 'null', '-');
  const medido = Number(/I:\s+(-?[\d.]+) LUFS/.exec(stderr.split('Summary:').pop())?.[1]);
  const ganho = Number.isFinite(medido) ? LUFS - medido : 0;
  await ffmpeg('-y', '-loglevel', 'error', '-i', raw, '-af', `${trim},volume=${ganho.toFixed(2)}dB,alimiter=limit=0.9:level=false`, '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '192k', file);
  rmSync(raw);
  const { stdout } = await run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', file]);
  return Math.round(Number(stdout) * 1000) / 1000;
}

function mostrarTempos(rel) {
  let cena = '';
  for (const r of rel) {
    if (r.cena !== cena) {
      cena = r.cena;
      console.log(`\n${cena}`);
    }
    const aviso = r.problema ? `  ⚠ ${r.problema}` : r.gerada ? '' : '  ⚠ sem áudio';
    console.log(`  ${r.de.toFixed(1).padStart(5)}–${r.ate.toFixed(1).padEnd(5)} ${r.dur.toFixed(2)} s  ${r.texto}${aviso}`);
  }
}

async function main() {
  const { voz, relatorioNarracao } = await carregar();
  if (!MOTORES[voz?.motor]) throw new Error(`retro.config.ts: \`voz.motor\` tem de ser ${Object.keys(MOTORES).join(', ')}.`);
  const assinatura = JSON.stringify(voz);
  const antigo = existsSync(manifestFile) ? JSON.parse(readFileSync(manifestFile, 'utf8')) : {};
  const mesmaVoz = antigo.voz === assinatura;
  const falas = mesmaVoz && !force ? { ...(antigo.falas ?? {}) } : {};
  const gravar = () => writeFileSync(manifestFile, JSON.stringify({ voz: assinatura, falas }, null, 2) + '\n');

  const pedidas = new Map(relatorioNarracao().map((r) => [r.chave, r.falado]));
  const fila = [...pedidas].filter(([chave]) => !falas[chave] || !existsSync(join(outDir, `${chave}.mp3`)));
  console.log(`${pedidas.size} falas · ${fila.length} a gerar (${voz.motor}${voz.voz ? `, ${voz.voz}` : ''})`);

  const trabalhador = async () => {
    for (let j = fila.shift(); j; j = fila.shift()) {
      const [chave, texto] = j;
      const raw = join(outDir, `${chave}.raw.mp3`);
      await gerar(voz, texto, raw);
      const dur = await preparar(raw, join(outDir, `${chave}.mp3`));
      falas[chave] = { texto, dur };
      gravar();
      console.log(`  ${dur.toFixed(2)} s  ${texto}`);
    }
  };
  await Promise.all(Array.from({ length: Math.min(PARALELO[voz.motor], fila.length) }, trabalhador));

  // Remove as falas que já não estão no roteiro.
  for (const chave of Object.keys(falas)) if (!pedidas.has(chave)) delete falas[chave];
  for (const f of readdirSync(outDir)) if (!pedidas.has(f.replace(/\.mp3$/, ''))) rmSync(join(outDir, f));
  gravar();

  // Tempos finais, já com as durações reais.
  const rel = (await carregar()).relatorioNarracao();
  mostrarTempos(rel);
  const problemas = rel.filter((r) => r.problema || !r.gerada);
  console.log(problemas.length ? `\n${problemas.length} fala(s) com aviso.` : '\nTodas as falas cabem nas cenas.');
}

main().catch((e) => {
  console.error(e.message ?? e);
  process.exitCode = 1;
});
