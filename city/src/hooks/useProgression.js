import { useCallback, useEffect, useMemo, useState } from 'react';
import { ITINERAIRES, TOUS } from '../donnees.js';

const CLE = 'faischap-city';
const lire = () => {
  try {
    const s = JSON.parse(localStorage.getItem(CLE));
    if (s?.faits) return { but: s.but === 'vendre' ? 'vendre' : 'acheter', faits: s.faits };
  } catch { /* stockage indisponible : on repart de zéro */ }
  return { but: 'acheter', faits: {} };
};

/** Progression gardée dans ce navigateur. faits[cle] = étape atteinte, ou 'fini'. */
export function useProgression() {
  const [etat, setEtat] = useState(lire);
  useEffect(() => { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch { /* rien à faire */ } }, [etat]);

  const noter = useCallback((cle, etape) => setEtat(e =>
    e.faits[cle] === 'fini' || e.faits[cle] === etape ? e : { ...e, faits: { ...e.faits, [cle]: etape } }), []);
  const choisir = useCallback(but => setEtat(e => ({ ...e, but })), []);
  const effacer = useCallback(() => setEtat(e => ({ ...e, faits: {} })), []);

  return useMemo(() => {
    const { but, faits } = etat;
    const statut = cle => faits[cle] === 'fini' ? 'fini' : cle in faits ? 'cours' : '';
    const prochaine = ITINERAIRES[but].find(c => statut(c) !== 'fini');
    return {
      but, faits, statut, noter, choisir, effacer,
      termines: TOUS.filter(p => statut(p.cle) === 'fini').length,
      suivant: TOUS.find(p => p.cle === prochaine) || TOUS.find(p => statut(p.cle) !== 'fini'),
    };
  }, [etat, noter, choisir, effacer]);
}
