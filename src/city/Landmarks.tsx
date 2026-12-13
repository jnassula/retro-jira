// Edifícios-ícone de cada bairro e os eventos do ano que acontecem neles.

import { useMemo, type ReactNode } from 'react';
import * as THREE from 'three';
import { clamp, easeInOutCubic, easeOutBack, easeOutCubic, progress, seeded } from '../anim';
import { nomeCurtoDoLugar } from '../config';
import { landedInDistrict } from '../data';
import { useVideoFrame } from '../FrameContext';
import { FPS } from '../timeline';
import { EPICOS_OBRA, EVENTOS, TOWER } from './eventos';
import { DISTRICTS, holeCenter, LOT_SPACING, OBRA_PORTAO, TRUCK_LOOP, type DistrictId } from './layout';
import { flagTexture, signTexture, towerTexture } from './textures';

type V3 = [number, number, number];

function Box({ p, s, c, e, ei = 0, r = 0.8, children }: { p: V3; s: V3; c: string; e?: string; ei?: number; r?: number; children?: ReactNode }) {
  return (
    <mesh position={p} castShadow receiveShadow>
      <boxGeometry args={s} />
      <meshStandardMaterial color={c} emissive={e ?? '#000000'} emissiveIntensity={ei} roughness={r} />
      {children}
    </mesh>
  );
}

/* ---------- Placas dos bairros ---------- */

function DistrictSign({ id, visible = 1 }: { id: DistrictId; visible?: number }) {
  const d = DISTRICTS[id];
  const tex = useMemo(() => signTexture(d.name, d.color), [d]);
  const southEdge = d.center[1] + ((d.rows - 1) * LOT_SPACING) / 2;
  const x = d.center[0] + (id === 'lugar2' ? -3.2 : id === 'lugar6' ? 3.2 : 0);
  const z = southEdge + 1.35;
  // Lugar sem grupo na configuração: sem placa.
  if (visible <= 0.001 || !d.name) return null;
  return (
    <group position={[x, 0, z]} rotation={[0, 0.55, 0]} scale={visible}>
      <Box p={[-1.5, 1.1, 0]} s={[0.12, 2.2, 0.12]} c="#3a4350" />
      <Box p={[1.5, 1.1, 0]} s={[0.12, 2.2, 0.12]} c="#3a4350" />
      <mesh position={[0, 2.35, 0.07]} castShadow>
        <planeGeometry args={[3.6, 0.9]} />
        <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={0.25} roughness={0.6} />
      </mesh>
      <Box p={[0, 2.35, 0]} s={[3.7, 1.0, 0.1]} c="#101722" />
    </group>
  );
}

/* ---------- Lugar 2: torre ---------- */

function Tower({ night }: { night: number }) {
  const frame = useVideoFrame();
  const d = DISTRICTS.lugar2;
  const [x, z] = holeCenter(d);
  const tex = useMemo(() => towerTexture(TOWER.cols, TOWER.rows), []);
  const blink = frame % 45 < 9;
  return (
    <group position={[x, 0, z]}>
      <mesh position={[0, TOWER.h / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[TOWER.w, TOWER.h, TOWER.w]} />
        <meshStandardMaterial map={tex.albedo} emissiveMap={tex.emissive} emissive="#ffffff" emissiveIntensity={0.32 + night * 0.9} color="#e4e6f2" roughness={0.45} metalness={0.1} />
      </mesh>
      <Box p={[0, TOWER.h + 0.5, 0]} s={[TOWER.w * 0.7, 1, TOWER.w * 0.7]} c={d.color} />
      <Box p={[0, TOWER.h + 2.2, 0]} s={[0.08, 2.4, 0.08]} c="#cfd3e0" />
      <mesh position={[0, TOWER.h + 3.45, 0]}>
        <sphereGeometry args={[0.14, 12, 12]} />
        <meshStandardMaterial color="#ff4d5e" emissive="#ff4d5e" emissiveIntensity={blink ? 3 : 0.2} />
      </mesh>
      {/* Porta */}
      <Box p={[0, 0.55, TOWER.w / 2 + 0.01]} s={[0.8, 1.1, 0.04]} c="#2a2d45" e="#ffe2a8" ei={night * 0.8} />
    </group>
  );
}

/* ---------- Lugar 1: armazém e camiões ---------- */

function Warehouse() {
  const [x, z] = holeCenter(DISTRICTS.lugar1);
  const roof = useMemo(() => {
    // Secção triangular (profundidade z, altura y), extrudida ao longo de x.
    const shape = new THREE.Shape();
    shape.moveTo(-1.6, 0);
    shape.lineTo(1.6, 0);
    shape.lineTo(0, 1.05);
    shape.closePath();
    const g = new THREE.ExtrudeGeometry(shape, { depth: 4.8, bevelEnabled: false });
    g.translate(0, 0, -2.4);
    g.rotateY(Math.PI / 2);
    return g;
  }, []);
  return (
    <group position={[x, 0, z]}>
      <Box p={[0, 1, 0]} s={[4.6, 2, 2.9]} c="#e6c98d" />
      <mesh geometry={roof} position={[0, 2, 0]} castShadow>
        <meshStandardMaterial color="#b9813a" roughness={0.7} />
      </mesh>
      {[-1.5, 0, 1.5].map((dx) => (
        <Box key={dx} p={[dx, 0.6, 1.46]} s={[1, 1.2, 0.05]} c="#6a5332" />
      ))}
    </group>
  );
}

function Trucks() {
  const frame = useVideoFrame();
  const segs = TRUCK_LOOP.map((p, i) => {
    const q = TRUCK_LOOP[(i + 1) % TRUCK_LOOP.length];
    return { p, q, len: Math.hypot(q[0] - p[0], q[1] - p[1]) };
  });
  const perimeter = segs.reduce((s, x) => s + x.len, 0);
  const count = Math.min(5, 1 + Math.floor(landedInDistrict('lugar1', frame) / 22));
  const speed = 3.2; // m/s
  return (
    <group>
      {Array.from({ length: 5 }, (_, k) => {
        if (k >= count) return null;
        let s = ((frame / FPS) * speed + (k * perimeter) / 5) % perimeter;
        let seg = segs[0];
        for (const x of segs) {
          if (s <= x.len) {
            seg = x;
            break;
          }
          s -= x.len;
        }
        const dx = (seg.q[0] - seg.p[0]) / seg.len;
        const dz = (seg.q[1] - seg.p[1]) / seg.len;
        // faixa da direita
        const px = seg.p[0] + dx * s - dz * 0.38;
        const pz = seg.p[1] + dz * s + dx * 0.38;
        const yaw = Math.atan2(dx, dz);
        return (
          <group key={k} position={[px, 0, pz]} rotation={[0, yaw, 0]}>
            <Box p={[0, 0.42, -0.2]} s={[0.55, 0.62, 1.05]} c="#f2f2f2" />
            <Box p={[0, 0.34, 0.5]} s={[0.55, 0.46, 0.4]} c={DISTRICTS.lugar1.color} />
          </group>
        );
      })}
    </group>
  );
}

/* ---------- Lugar 3: central ---------- */

function PowerPlant() {
  const frame = useVideoFrame();
  const d = DISTRICTS.lugar3;
  const [x, z] = holeCenter(d);
  const label = nomeCurtoDoLugar('lugar3').toUpperCase();
  const tex = useMemo(() => signTexture(label, d.color, { width: 384 }), [label, d.color]);
  const chimneys: [number, number][] = [
    [-0.9, -0.7],
    [0.9, -0.7],
  ];
  return (
    <group position={[x, 0, z]}>
      <Box p={[0, 1.2, 0.3]} s={[3.8, 2.4, 2.6]} c="#d8e6e4" />
      <Box p={[0, 2.5, 0.3]} s={[3.9, 0.2, 2.7]} c={d.color} />
      {chimneys.map(([cx, cz], i) => (
        <group key={i} position={[cx, 0, cz]}>
          <mesh position={[0, 2.8, 0]} castShadow>
            <cylinderGeometry args={[0.3, 0.42, 5.6, 16]} />
            <meshStandardMaterial color="#e9eef0" roughness={0.7} />
          </mesh>
          <mesh position={[0, 4.9, 0]}>
            <cylinderGeometry args={[0.31, 0.31, 0.4, 16]} />
            <meshStandardMaterial color={d.color} />
          </mesh>
          {Array.from({ length: 6 }, (_, k) => {
            const ph = ((frame / FPS) * 0.32 + k / 6 + i * 0.37) % 1;
            return (
              <mesh key={k} position={[Math.sin(ph * 5 + k) * 0.25, 5.7 + ph * 3.2, -ph * 0.8]} scale={0.25 + ph * 0.75}>
                <sphereGeometry args={[0.5, 10, 10]} />
                <meshStandardMaterial color="#f4f6f8" transparent opacity={(1 - ph) * 0.55} depthWrite={false} />
              </mesh>
            );
          })}
        </group>
      ))}
      {label && (
        <mesh position={[0, 1.45, 1.63]}>
          <planeGeometry args={[2.4, 0.8]} />
          <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={0.35} />
        </mesh>
      )}
    </group>
  );
}

/* ---------- Lugar 4: data center ---------- */

function DataCenter({ night }: { night: number }) {
  const frame = useVideoFrame();
  const d = DISTRICTS.lugar4;
  const [x, z] = holeCenter(d);
  const tick = Math.floor(frame / 6);
  return (
    <group position={[x, 0, z]}>
      <Box p={[0, 0.8, 0]} s={[4.2, 1.6, 4.2]} c="#dbe6f5" />
      <Box p={[0, 1.65, 0]} s={[4.3, 0.12, 4.3]} c={d.color} />
      {Array.from({ length: 4 }, (_, r) =>
        Array.from({ length: 6 }, (_, c) => {
          const on = seeded(`led${r}:${c}:${tick}`) > 0.35;
          return (
            <mesh key={`${r}-${c}`} position={[-1.6 + c * 0.64, 0.35 + r * 0.3, 2.111]}>
              <planeGeometry args={[0.36, 0.12]} />
              <meshStandardMaterial color="#0d1b33" emissive={on ? '#4fd1ff' : '#0d1b33'} emissiveIntensity={on ? 1.4 + night : 0} />
            </mesh>
          );
        }),
      )}
      {[-1.2, 0, 1.2].map((dx) => (
        <Box key={dx} p={[dx, 1.95, -0.9]} s={[0.7, 0.5, 0.7]} c="#9fb3cc" />
      ))}
    </group>
  );
}

/* ---------- Lugar 5: mercado e painel das campanhas ---------- */

function Market() {
  const frame = useVideoFrame();
  const d = DISTRICTS.lugar5;
  const [x, z] = holeCenter(d);
  const awnings = [d.color, '#f2b56d', '#6dc3f2'];
  // O painel muda de cor a cada campanha.
  const hue = (Math.floor(frame / (FPS * 13)) * 0.17) % 1;
  const panel = new THREE.Color().setHSL(hue, 0.65, 0.58);
  return (
    <group position={[x, 0, z]}>
      {[-1.4, 0, 1.4].map((dx, i) => (
        <group key={dx} position={[dx, 0, 0.6]}>
          <Box p={[0, 0.6, 0]} s={[1.15, 1.2, 1.4]} c="#f7efe6" />
          <Box p={[0, 1.15, 0.85]} s={[1.2, 0.08, 0.5]} c={awnings[i]} />
        </group>
      ))}
      <Box p={[0, 1.6, -1.2]} s={[0.12, 3.2, 0.12]} c="#3a4350" />
      <mesh position={[0, 3.3, -1.12]} castShadow>
        <boxGeometry args={[3.2, 1.4, 0.12]} />
        <meshStandardMaterial color={panel} emissive={panel} emissiveIntensity={0.25} />
      </mesh>
    </group>
  );
}

/* ---------- Lugar 6: obra, portão, bandeiras, inauguração ---------- */


function Portal({ glow }: { glow: number }) {
  const frame = useVideoFrame();
  const d = DISTRICTS.lugar6;
  const [cx, cz] = d.center;
  const w = d.cols * LOT_SPACING + 0.6;
  const h = d.rows * LOT_SPACING + 0.6;

  const kickoff = EVENTOS.obraInicio;
  const slab = easeOutCubic(progress(frame, kickoff, kickoff + 45));
  const craneIn = easeOutBack(progress(frame, kickoff + 20, kickoff + 55));
  const craneOut = 1 - easeInOutCubic(progress(frame, EVENTOS.gruaSai[0], EVENTOS.gruaSai[1]));
  const crane = craneIn * craneOut;
  const fenceOut = 1 - progress(frame, EVENTOS.vedacaoSai[0], EVENTOS.vedacaoSai[1]);

  const door = easeOutBack(progress(frame, EVENTOS.portao, EVENTOS.portao + 18));
  const doorLabel = nomeCurtoDoLugar('lugar6').toUpperCase();
  const doorTex = useMemo(() => signTexture(doorLabel || 'ENTRADA', d.color, { width: 256 }), [doorLabel, d.color]);
  const flags = useMemo(() => EPICOS_OBRA.map((n) => flagTexture(n, d.color)), [d.color]);
  const flagBase = EVENTOS.bandeiras;

  const lights = easeInOutCubic(progress(frame, EVENTOS.inauguracao[0], EVENTOS.inauguracao[1]));

  // Postes da vedação à volta do lote.
  const posts: [number, number][] = [];
  for (let i = 0; i <= 8; i++) {
    posts.push([cx - w / 2 + (i * w) / 8, cz - h / 2], [cx - w / 2 + (i * w) / 8, cz + h / 2]);
  }
  for (let i = 1; i < 6; i++) {
    posts.push([cx - w / 2, cz - h / 2 + (i * h) / 6], [cx + w / 2, cz - h / 2 + (i * h) / 6]);
  }

  const flagSpots: [number, number][] = [
    [cx - w / 2 + 0.2, cz - h / 2 - 0.3],
    [cx - 2.2, cz - h / 2 - 0.3],
    [cx + 2.2, cz - h / 2 - 0.3],
    [cx + w / 2 - 0.2, cz - h / 2 - 0.3],
    [cx + w / 2 + 0.3, cz],
    [cx + w / 2 - 0.2, cz + h / 2 + 0.3],
    [cx - w / 2 + 0.2, cz + h / 2 + 0.3],
  ];

  return (
    <group>
      {/* Vedação de obra */}
      {fenceOut > 0 &&
        posts.map(([px, pz], i) => (
          <Box key={i} p={[px, 0.35 * fenceOut, pz]} s={[0.08, 0.7 * fenceOut, 0.08]} c={i % 2 ? '#f28c28' : '#f4f4f4'} />
        ))}

      {fenceOut > 0 && (
        <group>
          <Box p={[cx, 0.52 * fenceOut, cz - h / 2]} s={[w, 0.06, 0.03]} c="#f28c28" e="#f28c28" ei={0.2} />
          <Box p={[cx, 0.52 * fenceOut, cz + h / 2]} s={[w, 0.06, 0.03]} c="#f28c28" e="#f28c28" ei={0.2} />
          <Box p={[cx - w / 2, 0.52 * fenceOut, cz]} s={[0.03, 0.06, h]} c="#f28c28" e="#f28c28" ei={0.2} />
          <Box p={[cx + w / 2, 0.52 * fenceOut, cz]} s={[0.03, 0.06, h]} c="#f28c28" e="#f28c28" ei={0.2} />
        </group>
      )}

      {/* Fundações */}
      {slab > 0 && <Box p={[cx, -0.04 - (1 - slab) * 0.3, cz]} s={[w, 0.1, h]} c="#c9cfd6" r={0.95} />}

      {/* Grua */}
      {crane > 0.01 && (
        <group position={[cx - w / 2 - 0.9, 0, cz - h / 2 + 1]} scale={[1, crane, 1]}>
          <Box p={[0, 4.6, 0]} s={[0.32, 9.2, 0.32]} c="#f2c230" />
          <group position={[0, 9.3, 0]} rotation={[0, -0.4 + Math.sin((frame / FPS) * 0.25) * 0.5, 0]}>
            <Box p={[3.2, 0, 0]} s={[8.4, 0.26, 0.26]} c="#f2c230" />
            <Box p={[-1.6, -0.1, 0]} s={[1.4, 0.6, 0.6]} c="#59606b" />
            <Box p={[5.6, -1.6, 0]} s={[0.03, 3.2, 0.03]} c="#333" />
            <Box p={[5.6, -3.3, 0]} s={[0.5, 0.2, 0.5]} c={d.color} />
          </group>
        </group>
      )}

      {/* Portão da obra, com o nome do grupo */}
      {door > 0.001 && (
        <group position={[OBRA_PORTAO[0], 0, OBRA_PORTAO[1]]} scale={door}>
          <Box p={[-1.05, 1.15, 0]} s={[0.26, 2.3, 0.26]} c="#e8f3ec" />
          <Box p={[1.05, 1.15, 0]} s={[0.26, 2.3, 0.26]} c="#e8f3ec" />
          <Box p={[0, 2.42, 0]} s={[2.6, 0.3, 0.32]} c={d.color} e={d.color} ei={0.4} />
          <mesh position={[0, 1.1, -0.02]} rotation={[0, Math.PI, 0]}>
            <planeGeometry args={[1.8, 0.9]} />
            <meshStandardMaterial map={doorTex} emissiveMap={doorTex} emissive="#ffffff" emissiveIntensity={0.6} />
          </mesh>
          <mesh position={[0, 1.1, 0.02]}>
            <planeGeometry args={[1.8, 0.9]} />
            <meshStandardMaterial map={doorTex} emissiveMap={doorTex} emissive="#ffffff" emissiveIntensity={0.6} />
          </mesh>
        </group>
      )}

      {/* Bandeiras: uma por épico do lugar 6 com entregas no ano (até 7) */}
      {flagSpots.slice(0, flags.length).map(([fx, fz], i) => {
        const p = easeOutBack(progress(frame, flagBase + i * 9, flagBase + i * 9 + 16));
        if (p <= 0.001) return null;
        const wave = Math.sin((frame / FPS) * 3 + i) * 0.12;
        return (
          <group key={i} position={[fx, 0, fz]} scale={p}>
            <Box p={[0, 1.3, 0]} s={[0.06, 2.6, 0.06]} c="#e6e9ee" />
            <mesh position={[0.62, 2.25, 0]} rotation={[0, 0.55 + wave, 0]}>
              <planeGeometry args={[1.2, 0.6]} />
              <meshStandardMaterial map={flags[i]} side={THREE.DoubleSide} emissive="#ffffff" emissiveMap={flags[i]} emissiveIntensity={0.25} />
            </mesh>
          </group>
        );
      })}

      {/* Inauguração: holofotes */}
      {lights > 0.001 &&
        [
          [cx - w / 2 - 0.6, cz - h / 2 - 0.6],
          [cx + w / 2 + 0.6, cz - h / 2 - 0.6],
          [cx + w / 2 + 0.6, cz + h / 2 + 0.6],
          [cx - w / 2 - 0.6, cz + h / 2 + 0.6],
        ].map(([lx, lz], i) => {
          const sway = Math.sin((frame / FPS) * 0.9 + i * 1.7) * 0.35;
          return (
            <group key={i} position={[lx, 0, lz]} rotation={[sway, 0, 0.25 * (i % 2 ? 1 : -1) + sway * 0.5]}>
              <mesh position={[0, 8, 0]}>
                <coneGeometry args={[1.6, 16, 24, 1, true]} />
                <meshBasicMaterial color="#d9ffe9" transparent opacity={0.13 * lights * (0.5 + glow * 0.5)} depthWrite={false} side={THREE.DoubleSide} blending={THREE.AdditiveBlending} />
              </mesh>
            </group>
          );
        })}
    </group>
  );
}

/* ---------- Tudo junto ---------- */

export function Landmarks({ night, portalGlow }: { night: number; portalGlow: number }) {
  const frame = useVideoFrame();
  const obraSign = easeOutBack(clamp(progress(frame, EVENTOS.placaObra[0], EVENTOS.placaObra[1])));
  return (
    <group>
      <Tower night={night} />
      <Warehouse />
      <Trucks />
      <PowerPlant />
      <DataCenter night={night} />
      <Market />
      <Portal glow={portalGlow} />
      <DistrictSign id="lugar1" />
      <DistrictSign id="lugar2" />
      <DistrictSign id="lugar3" />
      <DistrictSign id="lugar4" />
      <DistrictSign id="lugar5" />
      <DistrictSign id="lugar6" visible={obraSign} />
    </group>
  );
}
