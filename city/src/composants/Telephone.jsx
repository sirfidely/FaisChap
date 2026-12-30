import Ecran from './Ecrans.jsx';
import { useFenetre } from '../hooks/useFenetre.js';

/** Téléphone cliquable : toucher la zone entourée fait avancer, toucher ailleurs la fait réagir. */
export default function Telephone({ nom, cible, etape, surTouche }) {
  const { hauteur, etroit } = useFenetre();
  // Dessiné en 270 × 540, puis réduit à la place disponible
  const k = etroit ? Math.min(1, Math.max(0.62, (hauteur - 335) / 556)) : Math.min(1.12, (hauteur - 90) / 556);

  const toucher = e => {
    if (e.target.closest('[data-cible]')) return surTouche();
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    e.currentTarget.querySelector('[data-cible]')?.animate([{ transform: 'none' }, { transform: 'scale(1.07)' }, { transform: 'none' }], 500);
  };
  return (
    <div className="tel" style={{ '--k': k }} aria-hidden="true">
      <div className="ecran" onClick={toucher}><Ecran key={etape} nom={nom} cible={cible} /></div>
    </div>
  );
}
