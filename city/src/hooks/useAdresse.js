import { useCallback, useEffect, useState } from 'react';
import { QUARTIERS } from '../donnees.js';

const lire = liste => {
  const [qid, pid] = location.hash.slice(1).split('-');
  const quartier = liste.find(q => q.id === qid) || null;
  return { quartier, parcours: quartier?.parcours?.find(p => p.id === pid) || null };
};

/** L'adresse (#live, #live-regarder) garde le quartier et le parcours : on peut la partager. */
export function useAdresse(liste = QUARTIERS) {
  const [route, setRoute] = useState(() => lire(liste));
  useEffect(() => {
    const maj = () => setRoute(lire(liste));
    addEventListener('hashchange', maj);
    return () => removeEventListener('hashchange', maj);
  }, [liste]);
  const aller = useCallback(cle => { location.hash = cle; }, []);
  const quitter = useCallback(() => { history.replaceState(null, '', '#'); setRoute(lire(liste)); }, [liste]);
  return { ...route, aller, quitter };
}
