// Converte o export do Jira (CSV) em src/data/entregas.json, que o vídeo usa.
//
//   npm run data                      → lê o ficheiro de `dados` em retro.config.ts
//   npm run data -- caminho/export.csv
//
// Como exportar do Jira: Filtros → pesquisa avançada com o JQL do README → Exportar → "Exportar CSV (todos os campos)".
// Serve o CSV do Jira Cloud ou do Data Center, separado por vírgulas, ponto e vírgula ou tabs, com os cabeçalhos
// em inglês, português ou espanhol. Precisa das colunas: chave, resumo, tipo e data de resolução.
//
// Uma "entrega" = issue resolvida no ano de retro.config.ts, sem contar épicos (ou os tipos de `excluirTipos`).
// Cada entrega vai para o grupo (e o lugar da história) da primeira regra que casar: primeiro as regras fortes
// (projeto, épico, etiqueta, componente) de todos os grupos, depois as palavras no título; senão, `grupoPorOmissao`.

import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(root, 'src/data/entregas.json');

const MESES = [
  ['Janeiro', 'Jan'], ['Fevereiro', 'Fev'], ['Março', 'Mar'], ['Abril', 'Abr'],
  ['Maio', 'Mai'], ['Junho', 'Jun'], ['Julho', 'Jul'], ['Agosto', 'Ago'],
  ['Setembro', 'Set'], ['Outubro', 'Out'], ['Novembro', 'Nov'], ['Dezembro', 'Dez'],
];

async function carregarConfig() {
  const vite = await createServer({ root, logLevel: 'error', server: { middlewareMode: true }, appType: 'custom' });
  try {
    return (await vite.ssrLoadModule('/retro.config.ts')).default;
  } finally {
    await vite.close();
  }
}

/* ---------- CSV ---------- */

function detetarSeparador(texto) {
  const fim = texto.indexOf('\n');
  const linha = fim >= 0 ? texto.slice(0, fim) : texto;
  const fora = linha.split('"').filter((_, i) => i % 2 === 0).join('');
  const contar = (c) => fora.split(c).length - 1;
  return [',', ';', '\t'].sort((a, b) => contar(b) - contar(a))[0];
}

/** CSV com aspas, aspas duplicadas e quebras de linha dentro das células. */
function lerCsv(texto) {
  const sep = detetarSeparador(texto);
  const linhas = [];
  let linha = [];
  let cel = '';
  let aspas = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (aspas) {
      if (c === '"') {
        if (texto[i + 1] === '"') {
          cel += '"';
          i++;
        } else aspas = false;
      } else cel += c;
    } else if (c === '"' && cel === '') aspas = true;
    else if (c === sep) {
      linha.push(cel);
      cel = '';
    } else if (c === '\n' || c === '\r') {
      if (c === '\r' && texto[i + 1] === '\n') i++;
      linha.push(cel);
      cel = '';
      if (linha.some((x) => x !== '')) linhas.push(linha);
      linha = [];
    } else cel += c;
  }
  linha.push(cel);
  if (linha.some((x) => x !== '')) linhas.push(linha);
  return linhas;
}

const normalizar = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();

// Cabeçalhos aceites (já normalizados: minúsculas, sem acentos).
const COLUNAS = {
  chave: ['issue key', 'key', 'chave do item', 'chave da issue', 'chave do ticket', 'chave', 'clave de incidencia', 'clave'],
  id: ['issue id', 'id do item', 'id da issue', 'id', 'id de la incidencia'],
  resumo: ['summary', 'resumo', 'resumen', 'titulo'],
  tipo: ['issue type', 'tipo de item', 'tipo de issue', 'tipo de ticket', 'tipo de incidencia', 'tipo'],
  projeto: ['project key', 'chave do projeto', 'clave de proyecto'],
  responsavel: ['assignee', 'responsavel', 'responsable', 'atribuido a'],
  resolvido: ['resolved', 'resolvido', 'resolvida', 'data de resolucao', 'resuelta', 'fecha de resolucion', 'resolution date', 'resolutiondate'],
  pai: ['parent', 'parent id', 'parent key', 'pai', 'item principal', 'principal', 'custom field (epic link)', 'campo personalizado (epic link)', 'epic link'],
  resumoPai: ['parent summary', 'resumo do pai', 'resumo do item principal', 'resumen principal', 'resumen del principal'],
  etiquetas: ['labels', 'etiquetas', 'rotulos'],
  componentes: ['component/s', 'componente/s', 'componentes', 'components'],
};

function indices(cabecalho) {
  const norm = cabecalho.map(normalizar);
  const out = {};
  for (const [campo, nomes] of Object.entries(COLUNAS)) {
    const todos = [];
    for (const nome of nomes) norm.forEach((h, i) => h === nome && !todos.includes(i) && todos.push(i));
    out[campo] = todos;
  }
  return out;
}

/* ---------- Datas ---------- */

const MES_ABREV = {
  jan: 1, ene: 1, feb: 2, fev: 2, mar: 3, apr: 4, abr: 4, avr: 4, may: 5, mai: 5, jun: 6, jul: 7,
  aug: 8, ago: 8, aou: 8, sep: 9, set: 9, oct: 10, out: 10, okt: 10, nov: 11, dec: 12, dez: 12, dic: 12,
};

function mesPorNome(nome) {
  const n = normalizar(nome).replace(/[^a-z]/g, '');
  if (n.startsWith('juin')) return 6;
  if (n.startsWith('juil')) return 7;
  return MES_ABREV[n.slice(0, 3)] ?? null;
}

const ano4 = (a) => (a.length === 2 ? 2000 + Number(a) : Number(a));
const iso = (a, m, d) => `${a}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;

/** Converte as datas do Jira em AAAA-MM-DD. `diaPrimeiro` decide 03/04/2026 (true: 3 de abril). */
function lerData(txt, diaPrimeiro) {
  const t = txt.trim();
  if (!t) return null;
  let m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})/.exec(t);
  if (m) return iso(m[1], m[2], m[3]);
  m = /^(\d{1,2})[-/. ]+([A-Za-zÀ-ÿ.]{3,})[-/. ]+(\d{2,4})/.exec(t);
  if (m) {
    const mes = mesPorNome(m[2]);
    if (mes) return iso(ano4(m[3]), mes, m[1]);
  }
  m = /^(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})/.exec(t);
  if (m) return diaPrimeiro ? iso(ano4(m[3]), m[2], m[1]) : iso(ano4(m[3]), m[1], m[2]);
  return null;
}

/** Datas só com números: 13/04 é dia/mês; 04/13 é mês/dia. Na dúvida, dia primeiro (o habitual na Europa). */
function diaPrimeiroNasDatas(valores) {
  for (const v of valores) {
    const m = /^(\d{1,2})[-/.](\d{1,2})[-/.]\d{2,4}/.exec(v.trim());
    if (!m) continue;
    if (Number(m[1]) > 12) return true;
    if (Number(m[2]) > 12) return false;
  }
  return true;
}

/* ---------- Regras ---------- */

const pareceChave = (s) => /^[A-Z][A-Z0-9_]+-\d+$/.test(s);

function casa(regra, texto) {
  if (!texto) return false;
  if (regra instanceof RegExp) return regra.test(texto);
  return normalizar(texto) === normalizar(regra);
}

function regraForte(g, x) {
  if (g.projetos?.some((p) => normalizar(p) === normalizar(x.project))) return true;
  const epico = (e) => (typeof e === 'string' && pareceChave(e) ? e === x.epicKey : casa(e, x.epic) || (e instanceof RegExp && casa(e, x.epicKey)));
  if (g.epicos?.some(epico)) return true;
  if (g.etiquetas?.some((l) => x.labels.some((y) => normalizar(y) === normalizar(l)))) return true;
  if (g.componentes?.some((c) => x.components.some((y) => normalizar(y) === normalizar(c)))) return true;
  return false;
}

function regraPalavras(g, x) {
  return !!g.palavras?.some((p) => (p instanceof RegExp ? p.test(x.summary) : normalizar(x.summary).includes(normalizar(p))));
}

function validarConfig(cfg) {
  const erros = [];
  if (!Number.isInteger(cfg.ano)) erros.push('`ano` tem de ser um número (ex.: 2026).');
  if (!Array.isArray(cfg.grupos) || cfg.grupos.length === 0) erros.push('`grupos` precisa de pelo menos um grupo.');
  const vistos = new Set();
  for (const g of cfg.grupos ?? []) {
    if (![1, 2, 3, 4, 5, 6].includes(g.lugar)) erros.push(`O grupo "${g.nome}" tem lugar ${g.lugar}: tem de ser de 1 a 6.`);
    if (vistos.has(g.lugar)) erros.push(`Dois grupos no lugar ${g.lugar}: cada lugar só pode ter um.`);
    vistos.add(g.lugar);
    if (!/^#[0-9a-f]{6}$/i.test(g.cor ?? '')) erros.push(`O grupo "${g.nome}" precisa de uma cor como "#2FBF71".`);
  }
  if (!vistos.has(cfg.grupoPorOmissao)) erros.push(`\`grupoPorOmissao\` (${cfg.grupoPorOmissao}) não é o lugar de nenhum grupo.`);
  if (erros.length) throw new Error(`retro.config.ts:\n  - ${erros.join('\n  - ')}`);
}

/* ---------- Principal ---------- */

async function main() {
  const cfg = await carregarConfig();
  validarConfig(cfg);
  const arg = process.argv[2];
  const fich = arg ? (isAbsolute(arg) ? arg : join(process.cwd(), arg)) : join(root, cfg.dados);
  if (!existsSync(fich)) throw new Error(`Não encontro o export do Jira: ${fich}\nPonha o CSV em data/ e aponte \`dados\` em retro.config.ts para ele.`);

  const [cab, ...linhas] = lerCsv(readFileSync(fich, 'utf8').replace(/^﻿/, ''));
  const col = indices(cab);
  const faltam = ['chave', 'resumo', 'tipo', 'resolvido'].filter((c) => col[c].length === 0);
  if (faltam.length) {
    throw new Error(
      `O CSV não tem as colunas: ${faltam.join(', ')}.\nCabeçalhos encontrados: ${cab.join(' | ')}\n` +
        'No Jira, exporte com "todos os campos" (ou ponha as colunas Chave, Resumo, Tipo e Resolvido na lista antes de exportar).',
    );
  }
  const um = (l, c) => (col[c].length ? (l[col[c][0]] ?? '').trim() : '');
  const varios = (l, c) => col[c].map((i) => (l[i] ?? '').trim()).filter(Boolean);
  const diaPrimeiro = diaPrimeiroNasDatas(linhas.map((l) => um(l, 'resolvido')));

  // id → (chave, resumo), para o pai que vem como id numérico (Jira Cloud).
  const porId = new Map();
  const porChave = new Map();
  for (const l of linhas) {
    const x = { chave: um(l, 'chave'), resumo: um(l, 'resumo') };
    if (um(l, 'id')) porId.set(um(l, 'id'), x);
    porChave.set(x.chave, x);
  }

  const excluir = new Set((cfg.excluirTipos ?? ['Epic', 'Épico', 'Epopeia']).map(normalizar));
  const ano = String(cfg.ano);
  let semData = 0;
  const brutas = [];
  for (const l of linhas) {
    const date = lerData(um(l, 'resolvido'), diaPrimeiro);
    if (!date) {
      if (um(l, 'resolvido')) semData++;
      continue;
    }
    if (!date.startsWith(`${ano}-`) || excluir.has(normalizar(um(l, 'tipo')))) continue;
    const key = um(l, 'chave');
    const paiTxt = col.pai.map((i) => (l[i] ?? '').trim()).find(Boolean) ?? '';
    const pai = pareceChave(paiTxt) ? (porChave.get(paiTxt) ?? { chave: paiTxt, resumo: '' }) : porId.get(paiTxt);
    brutas.push({
      key,
      date,
      project: um(l, 'projeto') || key.split('-')[0],
      summary: um(l, 'resumo'),
      assignee: um(l, 'responsavel'),
      epicKey: pai?.chave ?? '',
      epic: um(l, 'resumoPai') || pai?.resumo || '',
      labels: varios(l, 'etiquetas'),
      components: varios(l, 'componentes'),
    });
  }
  if (semData) console.warn(`⚠ ${semData} issue(s) com uma data de resolução que não percebi: ficaram de fora.`);
  if (brutas.length === 0) throw new Error(`Nenhuma issue resolvida em ${ano} no CSV. O \`ano\` em retro.config.ts está certo?`);

  const grupos = cfg.grupos;
  const porOmissao = [];
  const issues = brutas
    .map((x) => {
      const g = grupos.find((g) => regraForte(g, x)) ?? grupos.find((g) => regraPalavras(g, x));
      if (!g) porOmissao.push(x);
      const lugar = g ? g.lugar : cfg.grupoPorOmissao;
      return { key: x.key, date: x.date, project: x.project, district: `lugar${lugar}`, summary: x.summary, assignee: x.assignee, epic: x.epic };
    })
    .sort((a, b) => (a.date === b.date ? a.key.localeCompare(b.key, 'en', { numeric: true }) : a.date.localeCompare(b.date)));

  const projetos = [...new Set(issues.map((x) => x.project))];
  const months = MESES.map(([label, short], i) => {
    const id = `${ano}-${String(i + 1).padStart(2, '0')}`;
    const inMonth = issues.filter((x) => x.date.startsWith(id));
    const byProject = Object.fromEntries(projetos.map((p) => [p, 0]));
    const byDistrict = {};
    for (const x of inMonth) {
      byProject[x.project]++;
      byDistrict[x.district] = (byDistrict[x.district] ?? 0) + 1;
    }
    return { id, label, short, total: inMonth.length, byProject, byDistrict };
  });

  const byDistrict = {};
  for (const x of issues) byDistrict[x.district] = (byDistrict[x.district] ?? 0) + 1;
  const contagem = new Map();
  for (const x of issues) if (x.assignee) contagem.set(x.assignee, (contagem.get(x.assignee) ?? 0) + 1);
  const responsaveis = [...contagem].sort((a, b) => b[1] - a[1]).map(([nome, entregas]) => ({ nome, entregas }));

  const out = {
    fonte: cfg.fonte,
    ano: cfg.ano,
    dataAte: issues.at(-1).date,
    total: issues.length,
    byDistrict,
    months,
    responsaveis,
    issues,
  };
  writeFileSync(OUT, JSON.stringify(out, null, 1) + '\n');

  console.log(`${issues.length} entregas de ${ano} (até ${out.dataAte}) → ${relative(root, OUT)}\n`);
  console.log('Por grupo:');
  for (const g of [...grupos].sort((a, b) => a.lugar - b.lugar)) {
    console.log(`  lugar ${g.lugar}  ${String(byDistrict[`lugar${g.lugar}`] ?? 0).padStart(4)}  ${g.nome}`);
  }
  console.log(`\nPor mês: ${months.map((m) => `${m.short} ${m.total}`).join(' · ')}`);
  if (porOmissao.length) {
    const g = grupos.find((g) => g.lugar === cfg.grupoPorOmissao);
    console.log(`\n${porOmissao.length} sem regra, foram para "${g.nome}" (grupoPorOmissao). Alguns:`);
    for (const x of porOmissao.slice(0, 12)) console.log(`  ${x.key.padEnd(12)} ${x.summary.slice(0, 80)}${x.epic ? `  [épico: ${x.epic}]` : ''}`);
  }
  for (const g of grupos) if (!byDistrict[`lugar${g.lugar}`]) console.warn(`⚠ O grupo "${g.nome}" ficou sem entregas: veja as regras.`);
  const cedo = issues.filter((x) => x.district === 'lugar6' && x.date < `${ano}-06`).length;
  if (cedo) console.warn(`⚠ ${cedo} entrega(s) do lugar 6 antes de junho. Nas histórias, o lugar 6 é a obra que começa em junho: essas acendem-se quando a obra começa.`);
}

main().catch((e) => {
  console.error(e.message ?? e);
  process.exitCode = 1;
});
