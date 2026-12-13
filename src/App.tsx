import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { flushSync } from 'react-dom';
import { City } from './city/City';
import { FrameContext } from './FrameContext';
import { Overlay } from './overlay/Overlay';
import { NARRACAO_AUDIO, type FalaAgendada } from './narracao';
import { Player } from './Player';
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from './timeline';

declare global {
  interface Window {
    /** Interface usada por scripts/render.mjs para capturar frame a frame. */
    __retro?: {
      ready: boolean;
      fps: number;
      totalFrames: number;
      width: number;
      height: number;
      setFrame: (frame: number) => Promise<void>;
      /** Falas da narração com o instante em que entram, para a mistura de áudio. */
      narracao: FalaAgendada[];
    };
  }
}

const params = new URLSearchParams(location.search);
const RENDER_MODE = params.has('render');
const START_FRAME = Number(params.get('frame') ?? 0);
/** `?camada=legendas`: só a camada 2D (legendas, cartões, contador), com fundo transparente, para pôr por cima do render do Blender. */
const SO_LEGENDAS = params.get('camada') === 'legendas';
if (SO_LEGENDAS) document.documentElement.classList.add('so-legendas');

const nextPaint = () => new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r())));

export function App() {
  const [frame, setFrame] = useState(START_FRAME);
  const invalidateRef = useRef<(() => void) | null>(null);
  const [scale, setScale] = useState(1);

  const onReady = useCallback((invalidate: () => void) => {
    invalidateRef.current = invalidate;
  }, []);

  // Modo render: expõe setFrame ao Puppeteer.
  useEffect(() => {
    if (!RENDER_MODE) return;
    window.__retro = {
      ready: false,
      fps: FPS,
      totalFrames: TOTAL_FRAMES,
      width: WIDTH,
      height: HEIGHT,
      setFrame: async (f: number) => {
        flushSync(() => setFrame(f));
        invalidateRef.current?.();
        await nextPaint();
      },
      narracao: NARRACAO_AUDIO,
    };
    const wait = setInterval(() => {
      if ((invalidateRef.current || SO_LEGENDAS) && window.__retro) {
        window.__retro.ready = true;
        clearInterval(wait);
      }
    }, 50);
    return () => clearInterval(wait);
  }, []);

  // Pré-visualização: o palco 1920×1080 escala para caber na janela.
  useLayoutEffect(() => {
    if (RENDER_MODE) return;
    const fit = () => setScale(Math.min((window.innerWidth - 32) / WIDTH, (window.innerHeight - 140) / HEIGHT));
    fit();
    window.addEventListener('resize', fit);
    return () => window.removeEventListener('resize', fit);
  }, []);

  const stage = (
    <div className="stage" style={{ width: WIDTH, height: HEIGHT }}>
      {!SO_LEGENDAS && <City renderMode={RENDER_MODE} onReady={onReady} />}
      <Overlay />
    </div>
  );

  return (
    <FrameContext.Provider value={frame}>
      {RENDER_MODE ? (
        stage
      ) : (
        <div className="preview">
          <div className="stage-frame" style={{ width: WIDTH * scale, height: HEIGHT * scale }}>
            <div style={{ transform: `scale(${scale})`, transformOrigin: '0 0' }}>{stage}</div>
          </div>
          <Player frame={frame} setFrame={setFrame} />
        </div>
      )}
    </FrameContext.Provider>
  );
}
