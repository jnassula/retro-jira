import { Canvas, useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import * as THREE from 'three';
import { progress, rgbToCss } from '../anim';
import { useVideoFrame } from '../FrameContext';
import { HEIGHT, WIDTH } from '../timeline';
import { CameraRig } from './CameraRig';
import { EVENTOS } from './eventos';
import { Floors } from './Floors';
import { Ground } from './Ground';
import { Landmarks } from './Landmarks';
import { lookAt } from './look';

/** Dá ao modo de render acesso ao `invalidate` do three.js. */
function RenderBridge({ onReady }: { onReady: (invalidate: () => void) => void }) {
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => onReady(invalidate), [invalidate, onReady]);
  return null;
}

const SUN_AZ = -0.9;

function World() {
  const frame = useVideoFrame();
  const look = lookAt(frame);
  const portalGlow = progress(frame, EVENTOS.inauguracao[0], EVENTOS.inauguracao[1]);
  const sunDist = 70;
  const sunPos: [number, number, number] = [
    Math.cos(look.sunEl) * Math.sin(SUN_AZ) * sunDist,
    Math.sin(look.sunEl) * sunDist,
    Math.cos(look.sunEl) * Math.cos(SUN_AZ) * sunDist,
  ];
  const fogColor = new THREE.Color(...look.skyBottom);
  return (
    <>
      <fog attach="fog" args={['#ffffff', 85, 200]} color={fogColor} />
      <hemisphereLight color={new THREE.Color(...look.hemiSky)} groundColor={new THREE.Color(...look.hemiGround)} intensity={look.hemi} />
      <directionalLight
        position={sunPos}
        color={new THREE.Color(...look.sun)}
        intensity={look.sunIntensity}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-46}
        shadow-camera-right={46}
        shadow-camera-top={46}
        shadow-camera-bottom={-46}
        shadow-camera-near={1}
        shadow-camera-far={200}
        shadow-bias={-0.0004}
        shadow-normalBias={0.03}
      />
      <CameraRig />
      <Ground look={look} />
      <Landmarks night={look.night} portalGlow={portalGlow} />
      <Floors night={look.night} portalGlow={portalGlow} />
    </>
  );
}

const STARS = Array.from({ length: 140 }, (_, i) => {
  const r = (n: number) => {
    const x = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453;
    return x - Math.floor(x);
  };
  return { x: r(1) * 100, y: r(2) * 55, s: 1 + r(3) * 2.2, o: 0.4 + r(4) * 0.6 };
});

export function City({ renderMode, onReady }: { renderMode: boolean; onReady: (invalidate: () => void) => void }) {
  const frame = useVideoFrame();
  const look = lookAt(frame);
  const starAmount = Math.max(0, (look.night - 0.5) * 2);
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `linear-gradient(180deg, ${rgbToCss(look.skyTop)} 0%, ${rgbToCss(look.skyBottom)} 62%)`,
        }}
      />
      {starAmount > 0.01 && (
        <div style={{ position: 'absolute', inset: 0, opacity: starAmount }}>
          {STARS.map((s, i) => (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: `${s.x}%`,
                top: `${s.y}%`,
                width: s.s,
                height: s.s,
                borderRadius: '50%',
                background: '#fff',
                opacity: s.o,
              }}
            />
          ))}
        </div>
      )}
      <Canvas
        style={{ position: 'absolute', inset: 0, width: WIDTH, height: HEIGHT }}
        frameloop={renderMode ? 'demand' : 'always'}
        resize={{ offsetSize: true }}
        dpr={1}
        shadows={{ type: THREE.PCFSoftShadowMap }}
        gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }}
        camera={{ fov: 32, near: 0.5, far: 400, position: [40, 40, 40] }}
      >
        <RenderBridge onReady={onReady} />
        <World />
      </Canvas>
    </div>
  );
}
