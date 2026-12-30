const MOTS = { '': 'À découvrir', cours: 'En cours', fini: 'Terminé' };

/** Parcours d'un quartier, avec leur statut */
export default function Rangees({ quartier, statut, aller }) {
  return (
    <ul className="rangees">{quartier.parcours.map(p => {
      const cle = `${quartier.id}-${p.id}`, s = statut(cle);
      return <li key={cle}><button data-aller={cle} onClick={() => aller(cle)}><b className={`pt ${s}`} /><span>{p.nom}{p.vedette && <em className="une">À la une</em>}<small>{p.pourquoi}</small><small>{p.video ? 'En vidéo' : 'Pas à pas'} · {p.etapes.length} étapes · {MOTS[s]}</small></span></button></li>;
    })}</ul>
  );
}
