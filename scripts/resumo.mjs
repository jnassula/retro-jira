// Resumo do Jira para escrever o roteiro: o que aconteceu em cada mês, por grupo, com todas as entregas.
//
//   npm run resumo        → out/resumo-jira.md
//
// É o material de partida do roteiro (src/roteiro.ts), para ler à mão ou para dar ao Claude Code.

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(root, 'out/resumo-jira.md');

const vite = await createServer({ root, logLevel: 'error', server: { middlewareMode: true }, appType: 'custom' });
let cfg;
try {
  cfg = (await vite.ssrLoadModule('/retro.config.ts')).default;
} finally {
  await vite.close();
}
const data = JSON.parse(readFileSync(join(root, 'src/data/entregas.json'), 'utf8'));
const grupos = [...cfg.grupos].sort((a, b) => a.lugar - b.lugar);
const nome = (d) => grupos.find((g) => `lugar${g.lugar}` === d)?.nome ?? d;
const dataPt = (d) => d.split('-').reverse().join('/');

const l = [];
l.push(`# Resumo do Jira · ${cfg.titulo} ${data.ano} · ${cfg.equipa}`, '');
l.push(`${data.total} entregas resolvidas em ${data.ano}, até ${dataPt(data.dataAte)} (${data.fonte}).`, '');
l.push('## Grupos', '', '| Lugar | Grupo | Entregas |', '| --- | --- | ---: |');
for (const g of grupos) l.push(`| ${g.lugar} | ${g.nome} | ${data.byDistrict[`lugar${g.lugar}`] ?? 0} |`);
l.push('');

l.push('## Por mês', '', `| Mês | Total | ${grupos.map((g) => g.curto ?? g.nome).join(' | ')} |`, `| --- | ---: | ${grupos.map(() => '---:').join(' | ')} |`);
for (const m of data.months) l.push(`| ${m.label} | ${m.total} | ${grupos.map((g) => m.byDistrict[`lugar${g.lugar}`] ?? 0).join(' | ')} |`);
const recorde = data.months.reduce((a, b) => (b.total > a.total ? b : a));
l.push('', `Mês recorde: ${recorde.label} (${recorde.total}).`);
const primeiraObra = data.issues.find((x) => x.district === 'lugar6');
if (primeiraObra) l.push(`Primeira entrega do lugar 6 (${nome('lugar6')}): ${primeiraObra.key}, ${dataPt(primeiraObra.date)}.`);

// Dias com muitas entregas e épicos com mais entregas: boas pistas para o roteiro.
const porDia = new Map();
for (const x of data.issues) porDia.set(x.date, (porDia.get(x.date) ?? 0) + 1);
const dias = [...porDia].sort((a, b) => b[1] - a[1]).slice(0, 5);
l.push('', `Dias com mais entregas: ${dias.map(([d, n]) => `${dataPt(d)} (${n})`).join(', ')}.`);
const porEpico = new Map();
for (const x of data.issues) if (x.epic) porEpico.set(x.epic, (porEpico.get(x.epic) ?? 0) + 1);
l.push(`Épicos com mais entregas: ${[...porEpico].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([e, n]) => `${e} (${n})`).join(', ')}.`);
l.push(`Quem mais entregou: ${data.responsaveis.slice(0, 8).map((r) => `${r.nome} (${r.entregas})`).join(', ')}.`, '');

for (const m of data.months) {
  l.push(`## ${m.label} · ${m.total} entregas`, '');
  const doMes = data.issues.filter((x) => x.date.startsWith(m.id));
  for (const g of grupos) {
    const lista = doMes.filter((x) => x.district === `lugar${g.lugar}`);
    if (!lista.length) continue;
    l.push(`### ${g.nome} (${lista.length})`, '');
    for (const x of lista) l.push(`- ${x.key} · ${dataPt(x.date).slice(0, 5)} · ${x.summary}${x.epic ? ` _(${x.epic})_` : ''}${x.assignee ? ` · ${x.assignee}` : ''}`);
    l.push('');
  }
}

mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, l.join('\n'));
console.log(`${OUT}\nMês recorde: ${recorde.label} (${recorde.total}) · ${data.total} entregas.`);
