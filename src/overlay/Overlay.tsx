// Camada 2D por cima da cidade: mês, contador, destaques do Jira, legendas e cartões.

import type { CSSProperties } from 'react';
import { easeOutCubic, progress, window01 } from '../anim';
import { ANO, CONFIG, corDoLugar, CREDITOS, EQUIPA, TITULO } from '../config';
import { DATA, landedInMonth, landedTotal } from '../data';
import { falasDaCena } from '../narracao';
import { useVideoFrame } from '../FrameContext';
import type { Card, Highlight } from '../roteiro';
import { FPS, sceneAt, TIMELINE, type TimedScene } from '../timeline';
import './overlay.css';

const DISTRICT_BY_KEY = new Map(DATA.issues.map((x) => [x.key, x.district]));

function highlightColor(h: Highlight) {
  const district = h.keys.map((k) => DISTRICT_BY_KEY.get(k)).find(Boolean);
  return district ? corDoLugar(district) : '#ffffff';
}

const fill = (text: string) => text.replaceAll('{total}', String(DATA.total)).replaceAll('{ano}', String(ANO));

/** Entrada: desliza e aparece. */
function enter(t: number, from: number, dur = 0.6, dx = 0, dy = 24): CSSProperties {
  const p = easeOutCubic(progress(t, from, from + dur));
  return { opacity: p, transform: `translate(${(1 - p) * dx}px, ${(1 - p) * dy}px)` };
}

/* ---------- Cabeçalho do mês ---------- */

/** Quanto um cartão central está visível agora (0..1). */
const cardVisibility = (scene: TimedScene, t: number) =>
  Math.max(0, ...(scene.cards ?? []).map((c) => window01(t, c.at - 0.3, c.at + c.dur + 0.3, 0.6, 0.6)));

function MonthHeader({ scene, t, frame }: { scene: TimedScene; t: number; frame: number }) {
  const month = DATA.months[scene.month!];
  const landed = landedInMonth(scene.month!, frame);
  const out = (1 - progress(t, scene.seconds - 0.5, scene.seconds)) * (1 - cardVisibility(scene, t));
  return (
    <div className="month-header" style={{ opacity: out }}>
      <div className="eyebrow" style={enter(t, 0.1, 0.5)}>
        {TITULO} <span className="dot">·</span> {EQUIPA}
      </div>
      <div className="month-name" style={enter(t, 0.2, 0.7, 0, 40)}>
        {month.label}
      </div>
      {scene.tag && (
        <div className="tag" style={enter(t, 0.7, 0.5, -20, 0)}>
          {scene.tag}
        </div>
      )}
      <div className="counter" style={enter(t, 0.9, 0.5)}>
        <span className="counter-num">{landed}</span>
        <span className="counter-label">{landed === 1 ? 'entrega' : 'entregas'}</span>
      </div>
    </div>
  );
}

/* ---------- Destaques ---------- */

function Highlights({ scene, t }: { scene: TimedScene; t: number }) {
  const out = (1 - progress(t, scene.seconds - 0.7, scene.seconds - 0.1)) * (1 - cardVisibility(scene, t));
  return (
    <div className="highlights" style={{ opacity: out }}>
      {scene.highlights.map((h, i) => {
        const start = 2.0 + i * 1.9;
        return (
          <div key={i} className="highlight" style={{ ...enter(t, start, 0.55, 60, 0), borderLeftColor: highlightColor(h) }}>
            <div className="highlight-text">{h.text}</div>
            <div className="highlight-keys">{h.keys.join('  ·  ')}</div>
          </div>
        );
      })}
    </div>
  );
}

/* ---------- Legenda (narração) ---------- */

function Caption({ scene, t }: { scene: TimedScene; t: number }) {
  // A legenda acompanha a voz: aparece 0,3 s antes e sai pouco depois de ela acabar.
  const f = falasDaCena(scene).find((x) => !x.fala.semLegenda && t >= x.de && t <= x.ate);
  if (!f) return null;
  const vis = window01(t, f.de, f.ate, 0.4, 0.35);
  if (vis <= 0) return null;
  return (
    <div className="caption" style={{ opacity: vis, transform: `translate(-50%, ${(1 - vis) * 10}px)` }}>
      {f.fala.texto}
    </div>
  );
}

/* ---------- Cartões centrais com letterbox ---------- */

function CenterCard({ card, t, big }: { card: Card; t: number; big?: boolean }) {
  const vis = window01(t, card.at, card.at + card.dur, 0.6, 0.6);
  if (vis <= 0) return null;
  const subIn = easeOutCubic(progress(t, card.at + 0.5, card.at + 1.2));
  return (
    <>
      <div className="letterbox top" style={{ transform: `translateY(${-(1 - vis) * 100}%)` }} />
      <div className="letterbox bottom" style={{ transform: `translateY(${(1 - vis) * 100}%)` }} />
      <div className="card-scrim" style={{ opacity: vis * 0.55 }} />
      <div className={`card ${big ? 'card-big' : ''}`} style={{ opacity: vis }}>
        <div className="card-text" style={{ transform: `translateY(${(1 - vis) * 20}px)` }}>
          {fill(card.text)}
        </div>
        {card.sub && (
          <div className="card-sub" style={{ opacity: subIn, transform: `translateY(${(1 - subIn) * 16}px)` }}>
            {fill(card.sub)}
          </div>
        )}
      </div>
    </>
  );
}

/* ---------- Barra do ano ---------- */

function YearBar({ frame, visible }: { frame: number; visible: number }) {
  const landed = landedTotal(frame);
  const ratio = landed / DATA.total;
  const current = sceneAt(frame).month;
  return (
    <div className="yearbar" style={{ opacity: visible }}>
      <div className="yearbar-track">
        <div className="yearbar-fill" style={{ width: `${ratio * 100}%` }} />
      </div>
      <div className="yearbar-months">
        {DATA.months.map((m, i) => (
          <span key={m.id} className={i === current ? 'on' : i < (current ?? -1) ? 'done' : ''}>
            {m.short}
          </span>
        ))}
      </div>
      <div className="yearbar-total">
        <strong>{landed}</strong> de {DATA.total} entregas em {ANO}
      </div>
    </div>
  );
}

/* ---------- Abertura e fecho ---------- */

function Opening({ scene, t }: { scene: TimedScene; t: number }) {
  const yearVis = window01(t, 0.8, 4.6, 1.2, 0.8);
  return (
    <>
      <div className="opening-year" style={{ opacity: yearVis * 0.92, transform: `translate(-50%, ${(1 - yearVis) * 30}px)` }}>
        {ANO}
      </div>
      <div className="opening-eyebrow" style={{ opacity: window01(t, 1.4, 4.6, 0.8, 0.6) }}>
        {CONFIG.titulo} <span className="dot">·</span> {EQUIPA}
      </div>
      {scene.cards?.map((c, i) => <CenterCard key={i} card={c} t={t} big />)}
    </>
  );
}

function Closing({ scene, t }: { scene: TimedScene; t: number }) {
  // Os nomes entram pouco depois do cartão; a fonte só no fim, depois da última fala.
  const creditsFrom = (scene.cards?.[0]?.at ?? 3) + 2.6;
  const lastCaption = Math.max(0, ...falasDaCena(scene).map((f) => f.ate));
  return (
    <>
      {scene.cards?.map((c, i) => <CenterCard key={i} card={c} t={t} big />)}
      <div className="credits">
        {CREDITOS.map((name, i) => (
          <span key={name} style={enter(t, creditsFrom + i * 0.5, 0.8)}>
            {name}
          </span>
        ))}
      </div>
      <div className="source" style={{ opacity: window01(t, lastCaption + 0.3, scene.seconds, 1, 1) }}>
        Fonte: {CONFIG.fonte} · issues resolvidas até {DATA.dataAte.split('-').reverse().join('/')}
      </div>
    </>
  );
}

/* ---------- Composição ---------- */

export function Overlay() {
  const frame = useVideoFrame();
  const scene = sceneAt(frame);
  const t = (frame - scene.start) / FPS;
  const isMonth = scene.month !== undefined;
  const lastMonth = TIMELINE.find((s) => s.id === 'fecho')!;
  const barVisible = isMonth ? 1 : scene.id === 'abertura' ? progress(t, scene.seconds - 1, scene.seconds) : 1 - progress(frame, lastMonth.start, lastMonth.start + FPS);

  return (
    <div className="overlay">
      {isMonth && <div className="scrim-tl" style={{ opacity: 1 - cardVisibility(scene, t) }} />}
      {isMonth && <MonthHeader scene={scene} t={t} frame={frame} />}
      {isMonth && <Highlights scene={scene} t={t} />}
      {isMonth && scene.cards?.map((c, i) => <CenterCard key={i} card={c} t={t} />)}
      {scene.id === 'abertura' && <Opening scene={scene} t={t} />}
      {scene.id === 'fecho' && <Closing scene={scene} t={t} />}
      <Caption scene={scene} t={t} />
      {barVisible > 0 && <YearBar frame={frame} visible={barVisible} />}
    </div>
  );
}
