import { useEffect, useState } from 'react';
import Icone from './Icone.jsx';
import Lecteur from './Lecteur.jsx';
import Rangees from './Rangees.jsx';
import Telephone from './Telephone.jsx';

/** Panneau de droite : les parcours du quartier, ou un parcours guidé sur le téléphone */
export default function Panneau({ ref, quartier, parcours, progression, aller, quitter }) {
  useEffect(() => { ref.current?.focus({ preventScroll: true }); }, [ref, quartier, parcours]);
  return (
    <aside id="panneau" ref={ref} className={parcours ? `guide ${parcours.video?.large ? 'horizontal' : ''}` : ''} aria-label={(parcours || quartier).nom} tabIndex={-1}>
      <button className="croix" onClick={quitter} aria-label="Revenir à la ville"><Icone nom="fermer" /></button>
      {parcours
        ? <Guide key={`${quartier.id}-${parcours.id}`} {...{ quartier, parcours, progression, aller, quitter }} />
        : <><div className="intro"><Icone nom={quartier.id} /><h2>{quartier.nom}</h2><p>{quartier.phrase}</p></div><Rangees quartier={quartier} statut={progression.statut} aller={aller} /></>}
    </aside>
  );
}

function Guide({ quartier, parcours, progression, aller, quitter }) {
  const { faits, noter, suivant } = progression;
  const cle = `${quartier.id}-${parcours.id}`, total = parcours.etapes.length;
  const [i, setI] = useState(() => !parcours.video && typeof faits[cle] === 'number' ? Math.min(faits[cle], total - 1) : 0);
  const [termine, setTermine] = useState(false);
  const [ecran, cible, titre, texte, ensuite, chapitre] = parcours.etapes[i];

  useEffect(() => { noter(cle, termine ? 'fini' : i); }, [cle, i, termine, noter]);
  const avancer = () => i === total - 1 ? setTermine(true) : setI(i + 1);
  // La progression s'écrit juste après l'affichage : ne jamais proposer le parcours qu'on vient de finir
  const suite = suivant?.cle === cle ? null : suivant;

  return <>
    {parcours.video
      ? <Lecteur video={parcours.video} etapes={parcours.etapes} etape={i} termine={termine} surEtape={setI} surFin={() => { setI(total - 1); setTermine(true); }} />
      : <Telephone nom={ecran} cible={termine ? null : cible} etape={i} surTouche={avancer} />}
    <div className="texte">
      <button className="lien" onClick={() => aller(quartier.id)}>{quartier.nom}</button>
      <h2>{parcours.nom}</h2>
      {i === 0 && !termine && <p className="pourquoi">{parcours.pourquoi}</p>}
      <div className="segments" aria-hidden="true">{parcours.etapes.map((e, k) => <i key={k} className={`${termine || k <= i ? 'on' : ''} ${k && e[5] !== parcours.etapes[k - 1][5] ? 'coupe' : ''}`} />)}</div>
      <div className="etape" aria-live="polite">{termine ? <>
        <small className="vert">Parcours terminé</small><h3>Bien joué !</h3>
        <p>{suite ? `La suite : ${suite.nom.charAt(0).toLowerCase() + suite.nom.slice(1)}, ${suite.q.id === quartier.id ? 'au même endroit' : `dans « ${suite.q.nom} »`}.` : 'Tu connais toute la ville.'}</p>
      </> : <>
        <small>{chapitre && <b className="chapitre">{chapitre}</b>}Étape {i + 1} sur {total}</small><h3>{titre}</h3><p>{texte}</p>
        {ensuite && <p className="ensuite"><b>Ensuite</b>{ensuite}</p>}
        {cible && <p className="astuce">Touche la zone entourée sur le téléphone.</p>}
      </>}</div>
      <div className="actions">
        {termine ? <button className="trait" onClick={() => { setI(0); setTermine(false); }}>Revoir</button>
          : <button className="trait" disabled={!i} onClick={() => setI(i - 1)}>Retour</button>}
        {termine ? <button className="rouge" data-suite onClick={() => suite ? aller(suite.cle) : quitter()}>{suite ? 'Parcours suivant' : 'Revenir à la ville'}</button>
          : <button className="rouge" data-pas onClick={avancer}>{i === total - 1 ? 'Terminer' : 'Étape suivante'}</button>}
      </div>
      {quartier.parcours.length > 1 && <button className="autres" onClick={() => aller(quartier.id)}>Voir les {quartier.parcours.length} parcours de « {quartier.nom} »</button>}
      <p className="note">Boutiques, prénoms et prix : exemples.</p>
    </div>
  </>;
}
