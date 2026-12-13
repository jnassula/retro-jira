// Um andar por entrega do Jira. Cai do céu no frame calculado em data.ts e assenta no lote do bairro.

import { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { clamp, easeInQuad, hexToRgb, progress } from '../anim';
import { DROPS_BY_DISTRICT, FALL_HEIGHT } from '../data';
import { useVideoFrame } from '../FrameContext';
import { DISTRICTS, DISTRICT_ORDER, FLOOR_HEIGHT, LOT_SIZE, type DistrictId } from './layout';
import { windowTextures } from './textures';

const FLASH_FRAMES = 12;
const SQUASH_FRAMES = 8;

const tmp = new THREE.Object3D();
const color = new THREE.Color();
const white = new THREE.Color('#ffffff');

function DistrictFloors({ district, night, glow }: { district: DistrictId; night: number; glow: number }) {
  const frame = useVideoFrame();
  const drops = DROPS_BY_DISTRICT[district];
  const mesh = useRef<THREE.InstancedMesh>(null);

  const { geometry, materials, baseColors } = useMemo(() => {
    const geometry = new THREE.BoxGeometry(LOT_SIZE, FLOOR_HEIGHT * 0.94, LOT_SIZE);
    geometry.translate(0, (FLOOR_HEIGHT * 0.94) / 2, 0);
    const { albedo, emissive } = windowTextures();
    const side = new THREE.MeshStandardMaterial({
      map: albedo,
      emissiveMap: emissive,
      emissive: new THREE.Color('#ffffff'),
      emissiveIntensity: 0,
      roughness: 0.75,
    });
    const roof = new THREE.MeshStandardMaterial({ roughness: 0.9 });
    // Ordem das faces da BoxGeometry: +x, -x, +y, -y, +z, -z
    const materials = [side, side, roof, roof, side, side];
    const [r, g, b] = hexToRgb(DISTRICTS[district].color);
    const base = new THREE.Color(r, g, b).lerp(white, 0.32);
    const baseColors = drops.map((d) => {
      const c = base.clone();
      const hsl = { h: 0, s: 0, l: 0 };
      c.getHSL(hsl);
      c.setHSL(hsl.h, hsl.s * (0.85 + d.tint * 0.25), clamp(hsl.l + (d.tint - 0.5) * 0.12, 0, 1));
      return c;
    });
    return { geometry, materials, baseColors };
  }, [district, drops]);

  useLayoutEffect(() => {
    const m = mesh.current;
    if (!m) return;
    drops.forEach((d, i) => {
      if (frame < d.dropFrame) {
        tmp.position.set(d.x, -50, d.z);
        tmp.scale.setScalar(0.0001);
      } else {
        const fall = progress(frame, d.dropFrame, d.landFrame);
        const y = d.y + (1 - easeInQuad(fall)) * FALL_HEIGHT;
        const sq = progress(frame, d.landFrame, d.landFrame + SQUASH_FRAMES);
        const squash = fall >= 1 ? 1 - 0.22 * Math.sin(sq * Math.PI) * (1 - sq) : 1;
        tmp.position.set(d.x, y, d.z);
        tmp.scale.set(1 + (1 - squash) * 0.5, squash, 1 + (1 - squash) * 0.5);
      }
      tmp.updateMatrix();
      m.setMatrixAt(i, tmp.matrix);
      const flash = frame >= d.landFrame ? 1 - progress(frame, d.landFrame, d.landFrame + FLASH_FRAMES) : 0;
      color.copy(baseColors[i]).lerp(white, flash * 0.85);
      m.setColorAt(i, color);
    });
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
    const side = materials[0] as THREE.MeshStandardMaterial;
    side.emissiveIntensity = night * 1.25 + glow * 1.6;
  }, [frame, drops, baseColors, materials, night, glow]);

  if (drops.length === 0) return null;
  return <instancedMesh ref={mesh} args={[geometry, materials, drops.length]} castShadow receiveShadow frustumCulled={false} />;
}

export function Floors({ night, portalGlow }: { night: number; portalGlow: number }) {
  return (
    <group>
      {DISTRICT_ORDER.map((d) => (
        <DistrictFloors key={d} district={d} night={night} glow={d === 'lugar6' ? portalGlow : 0} />
      ))}
    </group>
  );
}
