// Chão, estradas, árvores, clima (neve e folhas) e a árvore de Natal.

import { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { easeOutBack, progress, seeded } from '../anim';
import { useVideoFrame } from '../FrameContext';
import { FPS } from '../timeline';
import type { Look } from './look';
import { TREES } from './cenario';
import { EVENTOS } from './eventos';
import { ROAD_WIDTH, ROADS, XMAS_TREE } from './layout';

const tmp = new THREE.Object3D();
const col = new THREE.Color();

/* ---------- Chão e estradas ---------- */

function Roads() {
  const dashes = useMemo(() => {
    const out: { x: number; z: number; rot: number }[] = [];
    for (const [x1, z1, x2, z2] of ROADS) {
      const len = Math.hypot(x2 - x1, z2 - z1);
      const n = Math.floor(len / 2.2);
      for (let i = 0; i < n; i++) {
        const t = (i + 0.5) / n;
        out.push({ x: x1 + (x2 - x1) * t, z: z1 + (z2 - z1) * t, rot: x1 === x2 ? 0 : Math.PI / 2 });
      }
    }
    return out;
  }, []);
  const dashRef = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = dashRef.current!;
    dashes.forEach((d, i) => {
      tmp.position.set(d.x, 0.025, d.z);
      tmp.rotation.set(0, d.rot, 0);
      tmp.scale.set(1, 1, 1);
      tmp.updateMatrix();
      m.setMatrixAt(i, tmp.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  }, [dashes]);
  return (
    <group>
      {ROADS.map(([x1, z1, x2, z2], i) => {
        const vertical = x1 === x2;
        const len = Math.hypot(x2 - x1, z2 - z1);
        return (
          <mesh key={i} position={[(x1 + x2) / 2, 0.012, (z1 + z2) / 2]} receiveShadow>
            <boxGeometry args={vertical ? [ROAD_WIDTH, 0.02, len] : [len, 0.02, ROAD_WIDTH]} />
            <meshStandardMaterial color="#5a626d" roughness={0.95} />
          </mesh>
        );
      })}
      <instancedMesh ref={dashRef} args={[undefined, undefined, dashes.length]}>
        <boxGeometry args={[0.08, 0.01, 0.8]} />
        <meshBasicMaterial color="#e9e3cf" />
      </instancedMesh>
    </group>
  );
}

/* ---------- Árvores ---------- */

function Trees({ look }: { look: Look }) {
  const crowns = useRef<THREE.InstancedMesh>(null);
  const caps = useRef<THREE.InstancedMesh>(null);
  const trunks = useRef<THREE.InstancedMesh>(null);

  useLayoutEffect(() => {
    TREES.forEach((t, i) => {
      tmp.rotation.set(0, t.v * 6, 0);
      tmp.position.set(t.x, 0.45 * t.s, t.z);
      tmp.scale.set(t.s, t.s, t.s);
      tmp.updateMatrix();
      trunks.current!.setMatrixAt(i, tmp.matrix);
      tmp.position.set(t.x, 1.35 * t.s, t.z);
      tmp.updateMatrix();
      crowns.current!.setMatrixAt(i, tmp.matrix);
    });
    trunks.current!.instanceMatrix.needsUpdate = true;
    crowns.current!.instanceMatrix.needsUpdate = true;
  }, []);

  useLayoutEffect(() => {
    TREES.forEach((t, i) => {
      col.setRGB(look.tree[0], look.tree[1], look.tree[2]);
      col.offsetHSL((t.v - 0.5) * 0.04, 0, (t.v - 0.5) * 0.1);
      crowns.current!.setColorAt(i, col);
      const c = look.snowCover;
      tmp.rotation.set(0, t.v * 6, 0);
      tmp.position.set(t.x, (1.35 + 0.42 * c) * t.s, t.z);
      tmp.scale.setScalar(t.s * 0.72 * Math.max(0.0001, c));
      tmp.updateMatrix();
      caps.current!.setMatrixAt(i, tmp.matrix);
    });
    crowns.current!.instanceColor!.needsUpdate = true;
    caps.current!.instanceMatrix.needsUpdate = true;
  }, [look.tree, look.snowCover]);

  return (
    <group>
      <instancedMesh ref={trunks} args={[undefined, undefined, TREES.length]} castShadow>
        <cylinderGeometry args={[0.1, 0.14, 0.9, 6]} />
        <meshStandardMaterial color="#6b4f3a" roughness={0.9} />
      </instancedMesh>
      <instancedMesh ref={crowns} args={[undefined, undefined, TREES.length]} castShadow receiveShadow>
        <icosahedronGeometry args={[0.75, 0]} />
        <meshStandardMaterial roughness={0.85} flatShading />
      </instancedMesh>
      <instancedMesh ref={caps} args={[undefined, undefined, TREES.length]}>
        <icosahedronGeometry args={[0.62, 0]} />
        <meshStandardMaterial color="#f7fbff" roughness={0.6} flatShading />
      </instancedMesh>
    </group>
  );
}

/* ---------- Neve e folhas ---------- */

const DOT = (() => {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const ctx = c.getContext('2d')!;
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.55, 'rgba(255,255,255,0.9)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
})();

const N_SNOW = 1600;
const N_LEAVES = 500;
const AREA = 70;
const TOP = 26;

function Particles({ n, amount, seed, speed, color, size, sway }: { n: number; amount: number; seed: string; speed: number; color: string; size: number; sway: number }) {
  const frame = useVideoFrame();
  const base = useMemo(
    () => Array.from({ length: n }, (_, i) => [(seeded(seed + i + 'x') - 0.5) * AREA, seeded(seed + i + 'y') * TOP, (seeded(seed + i + 'z') - 0.5) * AREA, seeded(seed + i + 'p')]),
    [n, seed],
  );
  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    return g;
  }, [n]);
  useLayoutEffect(() => {
    const pos = geom.attributes.position as THREE.BufferAttribute;
    const t = frame / FPS;
    base.forEach(([x, y, z, ph], i) => {
      const yy = (((y - t * speed * (0.7 + ph * 0.6)) % TOP) + TOP) % TOP;
      pos.setXYZ(i, x + Math.sin(t * 0.8 + ph * 10) * sway, yy, z + Math.cos(t * 0.6 + ph * 7) * sway);
    });
    pos.needsUpdate = true;
  }, [frame, base, geom, speed, sway]);
  if (amount <= 0.01) return null;
  return (
    <points geometry={geom} frustumCulled={false}>
      <pointsMaterial color={color} size={size} map={DOT} alphaTest={0.02} sizeAttenuation transparent opacity={amount} depthWrite={false} />
    </points>
  );
}

/* ---------- Natal ---------- */

function XmasTree() {
  const frame = useVideoFrame();
  const p = easeOutBack(progress(frame, EVENTOS.natal[0], EVENTOS.natal[1]));
  if (p <= 0.001) return null;
  const bulbs = Array.from({ length: 28 }, (_, i) => {
    const level = i / 28;
    const ang = i * 2.4;
    const r = 1.9 * (1 - level) + 0.2;
    return { x: Math.cos(ang) * r, y: 0.9 + level * 4.6, z: Math.sin(ang) * r, c: ['#ff4d5e', '#ffd25e', '#5ee3ff', '#9bff7a'][i % 4] };
  });
  const tick = Math.floor(frame / 10);
  return (
    <group position={[XMAS_TREE[0], 0, XMAS_TREE[1]]} scale={p}>
      <mesh position={[0, 0.35, 0]} castShadow>
        <cylinderGeometry args={[0.25, 0.3, 0.7, 8]} />
        <meshStandardMaterial color="#6b4f3a" />
      </mesh>
      {[0, 1, 2].map((k) => (
        <mesh key={k} position={[0, 1.6 + k * 1.5, 0]} castShadow>
          <coneGeometry args={[2.3 - k * 0.6, 2.4, 10]} />
          <meshStandardMaterial color="#2f7a4f" roughness={0.8} flatShading />
        </mesh>
      ))}
      <mesh position={[0, 6.2, 0]}>
        <octahedronGeometry args={[0.35, 0]} />
        <meshStandardMaterial color="#ffd25e" emissive="#ffd25e" emissiveIntensity={2} />
      </mesh>
      {bulbs.map((b, i) => {
        const on = (i + tick) % 3 !== 0;
        return (
          <mesh key={i} position={[b.x, b.y, b.z]}>
            <sphereGeometry args={[0.1, 8, 8]} />
            <meshStandardMaterial color={b.c} emissive={b.c} emissiveIntensity={on ? 2.4 : 0.2} />
          </mesh>
        );
      })}
    </group>
  );
}

/* ---------- Tudo junto ---------- */

export function Ground({ look }: { look: Look }) {
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[220, 220]} />
        <meshStandardMaterial color={new THREE.Color(...look.ground)} roughness={1} />
      </mesh>
      <Roads />
      <Trees look={look} />
      <XmasTree />
      <Particles n={N_SNOW} amount={look.snow} seed="snow" speed={2.2} color="#ffffff" size={0.16} sway={0.6} />
      <Particles n={N_LEAVES} amount={look.leaves} seed="leaf" speed={1.4} color="#e0843a" size={0.2} sway={1.6} />
    </group>
  );
}
