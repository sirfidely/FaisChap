import { VEDETTE } from '../donnees.js';

/** Parcours à la une : le premier article d'un vendeur. S'efface quand il est fait ou déjà proposé. */
export default function Vedette({ progression, aller }) {
  const { statut, suivant } = progression;
  if (statut(VEDETTE.cle) === 'fini' || suivant?.cle === VEDETTE.cle) return null;
  return (
    <section id="vedette" aria-label="À la une">
      <span><small>Tu veux vendre ?</small><b>{VEDETTE.nom}</b><em>En vidéo : poster ton article avec le bouton « Commander »</em></span>
      <button className="clair" onClick={() => aller(VEDETTE.cle)}>{statut(VEDETTE.cle) ? 'Reprendre' : 'Voir comment'}</button>
    </section>
  );
}
