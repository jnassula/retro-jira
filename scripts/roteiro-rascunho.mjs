// Primeiro rascunho do roteiro, gerado dos dados do Jira: uma cena por mês, com destaques escolhidos
// automaticamente e falas simples com os números do mês. É um ponto de partida: depois, afine à mão
// (ou peça ao Claude Code) os destaques e as falas, para contarem a história do ano.
//
//   npm run roteiro:rascunho              → escreve src/roteiro.ts (só se ainda for o roteiro de exemplo)
//   npm run roteiro:rascunho -- --forcar  → escreve por cima do roteiro atual
//
// As durações somam a duração da música (public/audio/trilha.mp3), se existir.

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const ROTEIRO = join(root, 'src/roteiro.ts');
const forcar = process.argv.includes('--forcar');

const atual = readFileSync(ROTEIRO, 'utf8');
if (!forcar && !atual.includes('Este é o roteiro de exemplo')) {
  console.error('src/roteiro.ts já não é o roteiro de exemplo. Para o substituir: npm run roteiro:rascunho -- --forcar');
  process.exit(1);
}

const vite = await createServer({ root, logLevel: 'error', server: { middlewareMode: true }, appType: 'custom' });
let cfg;
try {
  cfg = (await vite.ssrLoadModule('/retro.config.ts')).default;
} finally {
  await vite.close();
}
const data = JSON.parse(readFileSync(join(root, 'src/data/entregas.json'), 'utf8'));
const grupo = (d) => cfg.grupos.find((g) => `lugar${g.lugar}` === d);

/* ---------- Números por extenso (português de Portugal), para a voz ---------- */

const UN = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'onze', 'doze', 'treze', 'catorze', 'quinze', 'dezasseis', 'dezassete', 'dezoito', 'dezanove'];
const DEZ = ['', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa'];
const CEM = ['', 'cento', 'duzentos', 'trezentos', 'quatrocentos', 'quinhentos', 'seiscentos', 'setecentos', 'oitocentos', 'novecentos'];
function extenso(n) {
  if (n < 20) return UN[n];
  if (n < 100) return DEZ[Math.floor(n / 10)] + (n % 10 ? ` e ${UN[n % 10]}` : '');
  if (n === 100) return 'cem';
  if (n < 1000) return CEM[Math.floor(n / 100)] + (n % 100 ? ` e ${extenso(n % 100)}` : '');
  if (n < 2000) return 'mil' + (n % 1000 ? `${n % 1000 < 100 || n % 100 === 0 ? ' e' : ''} ${extenso(n % 1000)}` : '');
  if (n < 1_000_000) return `${extenso(Math.floor(n / 1000))} mil` + (n % 1000 ? `${n % 1000 < 100 || n % 100 === 0 ? ' e' : ''} ${extenso(n % 1000)}` : '');
  return String(n);
}
/** Troca os números de um texto pelo seu extenso (só para a voz). */
const falado = (t) => t.replace(/\d+/g, (x) => extenso(Number(x)));

/* ---------- Durações ---------- */

function duracaoMusica() {
  const f = join(root, 'public/audio/trilha.mp3');
  if (!existsSync(f)) return 270;
  try {
    return Math.round(Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', f]).toString()));
  } catch {
    return 270;
  }
}
const ABERTURA = 18;
const FECHO = 22;
const total = duracaoMusica();
const pesos = data.months.map((m) => Math.sqrt(Math.max(m.total, 1)));
const somaPesos = pesos.reduce((a, b) => a + b, 0);
const segundos = pesos.map((p) => Math.min(26, Math.max(14, Math.round(((total - ABERTURA - FECHO) * p) / somaPesos))));
// O que sobrar ou faltar por causa dos arredondamentos vai para o mês com mais entregas.
{
  const i = pesos.indexOf(Math.max(...pesos));
  segundos[i] += total - ABERTURA - FECHO - segundos.reduce((a, b) => a + b, 0);
}

/* ---------- Destaques ---------- */

/** Até 3 destaques por mês: uma entrega de cada um dos grupos com mais entregas, com um título de tamanho médio. */
function destaques(doMes) {
  const porGrupo = new Map();
  for (const x of doMes) porGrupo.set(x.district, [...(porGrupo.get(x.district) ?? []), x]);
  const ordem = [...porGrupo].sort((a, b) => b[1].length - a[1].length).slice(0, 3);
  return ordem.map(([, lista]) => {
    const bom = [...lista].sort((a, b) => Math.abs(a.summary.length - 48) - Math.abs(b.summary.length - 48))[0];
    return { text: bom.summary.length > 90 ? `${bom.summary.slice(0, 87)}…` : bom.summary, keys: [bom.key] };
  });
}

const recorde = data.months.reduce((a, b) => (b.total > a.total ? b : a));
const primeiraObra = data.months.findIndex((m) => (m.byDistrict.lugar6 ?? 0) > 0);
const ano = data.ano;

const cenas = [];
cenas.push({
  id: 'abertura',
  seconds: ABERTURA,
  highlights: [],
  narracao: [
    { texto: `Este é o nosso ${ano}, contado entrega a entrega.`, fala: `Este é o nosso ${extenso(ano)}, contado entrega a entrega.`, at: 1.0 },
    { texto: 'Cada entrega fechada no Jira vai ficar à vista.', at: 9.6 },
  ],
  cards: [{ text: '{total} entregas. 1 equipa.', at: 6.7, dur: 2.9 }],
});
data.months.forEach((m, i) => {
  const doMes = data.issues.filter((x) => x.date.startsWith(m.id));
  const hs = destaques(doMes);
  const top = Object.entries(m.byDistrict).sort((a, b) => b[1] - a[1])[0];
  const narracao = [];
  if (m.total === 0) narracao.push({ texto: `${m.label} foi um mês calmo.` });
  else {
    const g = grupo(top[0]);
    const l1 = `${m.label} fechou ${m.total} ${m.total === 1 ? 'entrega' : 'entregas'}${g && m.total > 3 ? `, a maior parte em ${g.nome}` : ''}.`;
    narracao.push({ texto: l1, fala: falado(l1) });
    if (hs[0]) narracao.push({ texto: `Um destaque: ${hs[0].text.replace(/[.…]$/, '')}.` });
  }
  const cena = { id: `m${String(i + 1).padStart(2, '0')}`, month: i, seconds: segundos[i], highlights: hs, narracao };
  if (m === recorde) {
    cena.tag = 'mês recorde';
    narracao.push({ texto: 'O nosso mês mais forte.' });
  } else if (i === primeiraObra && i > 0) {
    const g = grupo('lugar6');
    if (g) cena.tag = `nasce ${g.curto ?? g.nome}`;
  }
  if (i === 11 && data.dataAte < `${ano}-12-31`) cena.tag = cena.tag ?? 'em curso';
  cenas.push(cena);
});
cenas.push({
  id: 'fecho',
  seconds: FECHO,
  highlights: [],
  narracao: [
    { texto: `Doze meses. ${data.total} entregas.`, fala: `Doze meses. ${extenso(data.total)} entregas.`, at: 0.3 },
    { texto: 'Obrigado, Equipa.', semLegenda: true, at: 6.95 },
    { texto: `Que venha ${ano + 1}.`, fala: `Que venha ${extenso(ano + 1)}.`, at: 14 },
  ],
  cards: [{ text: '{ano} · {total} entregas', sub: 'Obrigado, Equipa.', at: 6.5, dur: 15.5 }],
});

// Escreve o ficheiro com os mesmos tipos do roteiro de exemplo.
const tipos = atual.slice(atual.indexOf("import type { DistrictId }"), atual.indexOf('export const SCENES'));
const cabecalho = `// Roteiro do vídeo: o que aparece e é dito em cada cena. É aqui que se conta a história do ano.
// Rascunho gerado por \`npm run roteiro:rascunho\` a ${new Date().toISOString().slice(0, 10)}, a partir de ${data.total} entregas.
// Afine os destaques e as falas (\`npm run resumo\` mostra tudo o que aconteceu em cada mês) e veja o README da história.
// Estrutura fixa: 'abertura', 'm01' … 'm12' e 'fecho'. As durações são livres.
// Tempos em segundos, relativos ao início da cena. Nos textos, {total} e {ano} são trocados pelos números.

`;
/** Valor JS como código TS legível: chaves sem aspas, textos entre plicas. */
function ts(v, ind = '') {
  const prox = `${ind}  `;
  if (typeof v === 'string') return `'${v.replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'`;
  if (typeof v !== 'object' || v === null) return String(v);
  if (Array.isArray(v)) {
    if (!v.length) return '[]';
    if (v.every((x) => typeof x !== 'object')) return `[${v.map((x) => ts(x)).join(', ')}]`;
    return `[\n${v.map((x) => `${prox}${ts(x, prox)},`).join('\n')}\n${ind}]`;
  }
  const campos = Object.entries(v).filter(([, x]) => x !== undefined);
  const curto = `{ ${campos.map(([k, x]) => `${k}: ${ts(x, prox)}`).join(', ')} }`;
  if (curto.length + ind.length < 110 && !curto.includes('\n')) return curto;
  return `{\n${campos.map(([k, x]) => `${prox}${k}: ${ts(x, prox)},`).join('\n')}\n${ind}}`;
}
writeFileSync(ROTEIRO, `${cabecalho}${tipos}export const SCENES: SceneDef[] = ${ts(cenas)};\n`);
console.log(`src/roteiro.ts: rascunho com ${cenas.length} cenas, ${cenas.reduce((a, c) => a + c.seconds, 0)} s (música: ${total} s).`);
console.log('Veja-o com `npm run dev` e afine os destaques e as falas.');
