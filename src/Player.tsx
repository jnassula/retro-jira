// Controlo da pré-visualização: play/pausa, barra de tempo e saltos por cena.
// Atalhos: espaço = play/pausa · ← → = 1 frame (com Shift, 1 s) · Home = início

import { useEffect, useRef, useState } from 'react';
import { DATA } from './data';
import { formatTime, FPS, sceneAt, TIMELINE, TOTAL_FRAMES } from './timeline';

export function Player({ frame, setFrame }: { frame: number; setFrame: (f: number | ((f: number) => number)) => void }) {
  const [playing, setPlaying] = useState(false);
  const last = useRef<number | null>(null);
  const acc = useRef(0);

  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    const tick = (now: number) => {
      if (last.current !== null) {
        acc.current += ((now - last.current) / 1000) * FPS;
        const steps = Math.floor(acc.current);
        if (steps > 0) {
          acc.current -= steps;
          setFrame((f) => {
            const next = f + steps;
            if (next >= TOTAL_FRAMES - 1) {
              setPlaying(false);
              return TOTAL_FRAMES - 1;
            }
            return next;
          });
        }
      }
      last.current = now;
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(raf);
      last.current = null;
      acc.current = 0;
    };
  }, [playing, setFrame]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.code === 'Space') {
        e.preventDefault();
        setPlaying((p) => !p);
      } else if (e.code === 'ArrowRight') {
        setFrame((f) => Math.min(TOTAL_FRAMES - 1, f + (e.shiftKey ? FPS : 1)));
      } else if (e.code === 'ArrowLeft') {
        setFrame((f) => Math.max(0, f - (e.shiftKey ? FPS : 1)));
      } else if (e.code === 'Home') {
        setFrame(0);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [setFrame]);

  // Mantém o frame no URL para partilhar um ponto exato (?frame=1234).
  useEffect(() => {
    if (playing) return;
    const url = new URL(location.href);
    url.searchParams.set('frame', String(frame));
    history.replaceState(null, '', url);
  }, [frame, playing]);

  const scene = sceneAt(frame);

  return (
    <div className="player">
      <button className="play" onClick={() => setPlaying((p) => !p)} aria-label={playing ? 'Pausar' : 'Reproduzir'}>
        {playing ? '❚❚' : '▶'}
      </button>
      <div className="timeline">
        <input type="range" min={0} max={TOTAL_FRAMES - 1} value={frame} onChange={(e) => setFrame(Number(e.target.value))} />
        <div className="scenes">
          {TIMELINE.map((s) => (
            <button
              key={s.id}
              className={s.id === scene.id ? 'on' : ''}
              style={{ flexGrow: s.frames }}
              onClick={() => setFrame(s.start)}
              title={`${s.id} · ${s.seconds}s`}
            >
              {s.month !== undefined ? DATA.months[s.month].short : s.id === 'abertura' ? 'Início' : 'Fim'}
            </button>
          ))}
        </div>
      </div>
      <div className="time">
        {formatTime(frame)} <span>/ {formatTime(TOTAL_FRAMES)}</span>
        <div className="frame-no">frame {frame}</div>
      </div>
    </div>
  );
}
