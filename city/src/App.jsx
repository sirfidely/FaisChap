import { useCallback, useEffect, useRef, useState } from 'react';
import { principal, QUARTIERS } from './donnees.js';
import { creerVille } from './ville.js';
import { placer } from './etiquettes.js';
import { useAdresse } from './hooks/useAdresse.js';
import { useProgression } from './hooks/useProgression.js';
import Icone from './composants/Icone.jsx';
import Panneau from './composants/Panneau.jsx';
import Progression from './composants/Progression.jsx';
import Rangees from './composants/Rangees.jsx';
import Vedette from './composants/Vedette.jsx';
import Recherche from './composants/Recherche.jsx';
import logotype from './assets/logotype-live.png';

const AIDE = 'Glisse pour tourner la ville, pince ou utilise la molette pour zoomer, touche un quartier pour le visiter.';
const COMMANDES = [
  ['plus', 'Zoomer', v => v.zoomer(1.3)], ['moins', 'Dézoomer', v => v.zoomer(1 / 1.3)],
  ['centrer', 'Recentrer', v => v.centrer()], ['tourner', 'Tourner la ville', v => v.tourner()],
];

/** Page du guide : la ville 3D, ses étiquettes, la progression et le panneau du quartier */
export default function App() {
  const { quartier, parcours, aller, quitter } = useAdresse();
  const progression = useProgression();
  const { statut, suivant } = progression;
  const [liste, setListe] = useState(false);
  const [sans3D, setSans3D] = useState(false);
  const [prete, setPrete] = useState(false);
  const [survol, setSurvol] = useState(null);
  const [message, setMessage] = useState({ texte: '', la: false });
  const hote = useRef(null), ville = useRef(null), etiquettes = useRef({}), panneau = useRef(null), retour = useRef(null);

  const dire = useCallback(texte => setMessage({ texte, la: true }), []);
  useEffect(() => {
    if (!message.la) return;
    const m = setTimeout(() => setMessage(x => ({ ...x, la: false })), 5000);
    return () => clearTimeout(m);
  }, [message]);

  const ouvrir = useCallback(cle => {
    if (!panneau.current) retour.current = document.activeElement;
    aller(cle);
  }, [aller]);

  /* Toucher un titre ou un bâtiment mène droit à sa vidéo */
  const entrer = useCallback(id => ouvrir(principal(id).cle), [ouvrir]);

  /* La ville vit hors de React : on la crée une fois, on la libère au démontage */
  useEffect(() => {
    const enListe = () => { setSans3D(true); setListe(true); dire("La vue 3D n'est pas disponible ici. Voici tous les parcours en liste."); };
    ville.current = creerVille(hote.current, {
      quartiers: QUARTIERS, surClic: entrer, surSurvol: setSurvol,
      surPret: ok => { if (ok) setPrete(true); else enListe(); },
      // Appelé à chaque image : on déplace les étiquettes sans repasser par un rendu React
      surImage: projeter => placer(QUARTIERS, etiquettes.current, projeter),
    });
    if (!ville.current) enListe();
    return () => { ville.current?.detruire(); ville.current = null; };
  }, [entrer, dire]);

  useEffect(() => { ville.current?.montrer(!liste); }, [liste]);

  /* Caméra et moto suivent le quartier ouvert */
  const deja = useRef(false);
  useEffect(() => {
    if (quartier) {
      const etroit = innerWidth < 900;
      ville.current?.aller(quartier, etroit ? 0 : -panneau.current.offsetWidth / 2, etroit ? -innerHeight * 0.3 : 0);
      deja.current = true;
    } else if (deja.current) {
      deja.current = false; ville.current?.centrer();
      if (retour.current?.isConnected) retour.current.focus({ preventScroll: true });
    }
  }, [quartier]);

  useEffect(() => {
    if (!quartier) return;
    const touche = e => { if (e.key === 'Escape') quitter(); };
    addEventListener('keydown', touche);
    return () => removeEventListener('keydown', touche);
  }, [quartier, quitter]);

  return (
    <div className={`app ${quartier ? 'ouvert' : ''} ${liste ? 'en-liste' : ''} ${prete ? 'prete' : ''}`}>
      <header className="tete">
        <div className="marque"><img src={logotype} alt="faischap.live" width="1278" height="317" /><h1>FaisChap <i>City</i></h1><p>De la vidéo à la livraison, apprends FaisChap geste par geste.</p></div>
        <div className="outils">
          <a className="passage" href="./rootmap.html">Voir la Rootmap</a>
          <div className="bascule" role="group" aria-label="Affichage">
            <button id="vue-3d" aria-pressed={!liste} disabled={sans3D} onClick={() => setListe(false)}>Vue 3D</button>
            <button id="vue-liste" aria-pressed={liste} onClick={() => setListe(true)}>Liste</button>
          </div>
          <Recherche aller={ouvrir} />
        </div>
      </header>

      <main>
        <div id="ville" ref={hote} aria-hidden="true" />
        {!prete && !liste && <p className="attente" role="status">La ville se construit…</p>}
        <nav id="etiquettes" aria-label="Quartiers">{QUARTIERS.map(q => {
          const n = q.parcours.filter(p => statut(`${q.id}-${p.id}`) === 'fini').length, t = q.parcours.length, prochain = suivant?.q.id === q.id;
          return (
            <button key={q.id} id={`et-${q.id}`} ref={e => { etiquettes.current[q.id] = e; }}
              className={`${n === t ? 'fini' : ''} ${prochain ? 'prochain' : ''} ${survol === q.id ? 'survol' : ''}`}
              aria-label={`${q.nom}, ${n} parcours terminés sur ${t}${prochain ? ', prochaine étape' : ''}`}
              onClick={() => entrer(q.id)} onPointerEnter={() => ville.current?.survoler(q.id)} onPointerLeave={() => ville.current?.survoler(null)}>
              <Icone nom={q.id} /><span><b className="long">{q.nom}</b><b className="court">{q.court}</b><small>{principal(q.id).video ? `Vidéo · ${n}/${t}` : `${n}/${t} parcours`}</small><span className="barre"><i style={{ width: `${n / t * 100}%` }} /></span></span>
            </button>
          );
        })}</nav>
        {liste && <section id="liste" aria-label="Tous les parcours">{QUARTIERS.map(q => (
          <div key={q.id}><h2><Icone nom={q.id} />{q.nom}</h2><p>{q.phrase}</p><Rangees quartier={q} statut={statut} aller={ouvrir} /></div>
        ))}</section>}
      </main>

      <div className="coin">
      <Vedette progression={progression} aller={ouvrir} />
      <Progression progression={progression} aller={ouvrir} surEffacer={() => { progression.effacer(); dire('Ta visite repart de zéro.'); }} />
      </div>
      <ul className="legende"><li><b className="pt" />À découvrir</li><li><b className="pt cours" />En cours</li><li><b className="pt fini" />Terminé</li></ul>
      <div className="commandes" role="group" aria-label="Commandes de la carte">
        {COMMANDES.map(([nom, label, agir]) => <button key={nom} data-cmd={nom} aria-label={label} title={label} onClick={() => ville.current && agir(ville.current)}><Icone nom={nom} /></button>)}
        <button data-cmd="aide" aria-label="Aide" title="Aide" onClick={() => dire(AIDE)}><Icone nom="aide" /></button>
      </div>

      {quartier && <Panneau ref={panneau} {...{ quartier, parcours, progression, quitter }} aller={ouvrir} />}
      <div id="toast" role="status" className={message.la ? 'la' : ''}>{message.texte}</div>
    </div>
  );
}
