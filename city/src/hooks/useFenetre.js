import { useEffect, useState } from 'react';

const mesurer = () => ({ hauteur: innerHeight, etroit: innerWidth < 900 });

/** Hauteur de la fenêtre et passage en composition mobile */
export function useFenetre() {
  const [taille, setTaille] = useState(mesurer);
  useEffect(() => {
    const maj = () => setTaille(mesurer());
    addEventListener('resize', maj);
    return () => removeEventListener('resize', maj);
  }, []);
  return taille;
}
