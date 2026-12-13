import '@fontsource-variable/instrument-sans';
import '@fontsource-variable/bricolage-grotesque';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { EQUIPA, TITULO } from './config';
import './styles.css';

// As placas 3D desenham texto em canvas: as fontes têm de estar carregadas antes.
document.title = `${TITULO} · ${EQUIPA}`;

async function boot() {
  await Promise.all([
    document.fonts.load('700 64px "Bricolage Grotesque Variable"'),
    document.fonts.load('500 30px "Instrument Sans Variable"'),
    document.fonts.load('600 30px "Instrument Sans Variable"'),
  ]);
  await document.fonts.ready;
  createRoot(document.getElementById('root')!).render(<App />);
}

boot();
