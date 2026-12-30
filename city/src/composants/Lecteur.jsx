import { useEffect, useRef } from 'react';
import { useFenetre } from '../hooks/useFenetre.js';

/**
 * Vidéo du parcours. L'étape écrite suit la lecture ; changer d'étape déplace la lecture.
 * « large » : vidéo horizontale avec du son.
 */
export default function Lecteur({ video, etapes, etape, termine, surEtape, surFin }) {
  const { hauteur, etroit } = useFenetre();
  const k = etroit ? Math.min(1, Math.max(0.62, (hauteur - 335) / 556)) : Math.min(1.12, (hauteur - 90) / 556);
  const lecteur = useRef(null), premiere = useRef(true);
  const etapeA = t => etapes.findLastIndex(e => e[0] <= t + 0.1);

  useEffect(() => {
    const v = lecteur.current, debut = premiere.current;
    premiere.current = false;
    if (termine) { v.pause(); return; }
    if (debut || Math.max(0, etapeA(v.currentTime)) !== etape) v.currentTime = etapes[etape][0] + 0.05;
    // La vidéo part dès l'ouverture, sauf si la personne a demandé moins de mouvement
    if (debut && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    v.play().catch(() => { /* lecture automatique refusée : le bouton lecture reste là */ });
  }, [etape, termine]); // eslint-disable-line react-hooks/exhaustive-deps

  const suivre = e => {
    const v = e.currentTarget, n = etapeA(v.currentTime);
    if (!termine && !v.seeking && n >= 0 && n !== etape) surEtape(n);
  };
  return (
    <div className={`lecteur ${video.large ? 'large' : ''}`} style={{ '--k': k }}>
      <video ref={lecteur} src={`${import.meta.env.BASE_URL}videos/${video.fichier}`} controls playsInline preload="auto"
        muted={!video.large} aria-label={video.titre} onTimeUpdate={suivre} onEnded={surFin} />
    </div>
  );
}
