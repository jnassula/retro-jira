// Descarrega do Poly Haven (CC0) os céus, texturas e modelos de blender/assets.json para blender/assets/.
// Só descarrega o que ainda não existe.
//
//   npm run blender:assets

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const lista = JSON.parse(readFileSync(join(root, 'blender/assets.json'), 'utf8'));
const destino = join(root, 'blender/assets');
const API = 'https://api.polyhaven.com';
const headers = { 'User-Agent': 'retro-jira-assets/1.0' };

async function getJson(url) {
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  return res.json();
}

async function baixar(url, ficheiro) {
  if (existsSync(ficheiro)) return false;
  mkdirSync(dirname(ficheiro), { recursive: true });
  for (let tentativa = 1; ; tentativa++) {
    try {
      const res = await fetch(url, { headers });
      if (!res.ok) throw new Error(`${res.status} ${url}`);
      writeFileSync(ficheiro, Buffer.from(await res.arrayBuffer()));
      return true;
    } catch (e) {
      if (tentativa >= 3) throw e;
    }
  }
}

/** Mapas de textura que o Blender usa (cor, normal OpenGL, rugosidade, AO+rugosidade+metal, deslocamento). */
const MAPAS = ['Diffuse', 'nor_gl', 'Rough', 'arm', 'Displacement'];

async function tarefas() {
  const out = [];
  for (const id of lista.ceus.lista) {
    const f = await getJson(`${API}/files/${id}`);
    const res = lista.ceus._resolucao;
    out.push([f.hdri[res].hdr.url, join(destino, 'ceus', `${id}_${res}.hdr`)]);
  }
  for (const id of lista.texturas.lista) {
    const f = await getJson(`${API}/files/${id}`);
    const res = lista.texturas._resolucao;
    for (const mapa of MAPAS) {
      const m = f[mapa]?.[res]?.jpg ?? f[mapa]?.[res]?.png;
      if (m) out.push([m.url, join(destino, 'texturas', id, m.url.split('/').pop())]);
    }
  }
  for (const id of lista.modelos.lista) {
    const f = await getJson(`${API}/files/${id}`);
    const g = f.gltf[lista.modelos._resolucao].gltf;
    const dir = join(destino, 'modelos', id);
    out.push([g.url, join(dir, g.url.split('/').pop())]);
    for (const [rel, inc] of Object.entries(g.include)) out.push([inc.url, join(dir, rel)]);
  }
  return out;
}

const todas = await tarefas();
let novas = 0;
const fila = [...todas];
await Promise.all(
  Array.from({ length: 6 }, async () => {
    for (let t = fila.shift(); t; t = fila.shift()) if (await baixar(...t)) novas++;
  }),
);
console.log(`${todas.length} ficheiros em blender/assets/ (${novas} novos)`);
