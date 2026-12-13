// Escreve out/blender/cena.json (src/blender/exportar.ts): o que o Blender precisa para montar a história.
//
//   npm run cena

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
export const CENA_JSON = join(root, 'out/blender/cena.json');

export async function exportarCena() {
  const vite = await createServer({ root, logLevel: 'error', server: { middlewareMode: true }, appType: 'custom' });
  try {
    const cena = (await vite.ssrLoadModule('/src/blender/exportar.ts')).exportarCena();
    mkdirSync(dirname(CENA_JSON), { recursive: true });
    writeFileSync(CENA_JSON, JSON.stringify(cena));
    return cena;
  } finally {
    await vite.close();
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const cena = await exportarCena();
  console.log(`${CENA_JSON}: ${cena.totalFrames} frames, ${cena.entregas.length} entregas`, cena.momentos);
}
