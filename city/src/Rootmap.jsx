import { useCallback, useEffect, useRef, useState } from 'react';
import { MODULES } from './modules.js';
import { creerVille } from './ville.js';
import { placer } from './etiquettes.js';
import { useAdresse } from './hooks/useAdresse.js';
import version from './rootmap-version.js';
import Icone from './composants/Icone.jsx';
import logotype from './assets/logotype-live.png';

const CARTE = { dossier: 'rootmap', version, route: [12, 6], cadre: [62, 66, 55], ombre: [82, 64], decale: 0 };
const AIDE = 'Glisser pour tourner la carte, pincer ou utiliser la molette pour zoomer, toucher un module pour lire sa description.';
const COMMANDES = [
  ['plus', 'Zoomer', v => v.zoomer(1.3)], ['moins', 'Dézoomer', v => v.zoomer(1 / 1.3)],
  ['centrer', 'Recentrer', v => v.centrer()], ['tourner', 'Tourner la carte', v => v.tourner()],
];

/** Rootmap : les 11 modules de FaisChap en ville 3D. Toucher un bâtiment ouvre sa description. */
export default function Rootmap() {
  const { quartier: module, aller, quitter } = useAdresse(MODULES);
  const [liste, setListe] = useState(false);
  const [sans3D, setSans3D] = useState(false);
  const [prete, setPrete] = useState(false);
  const [survol, setSurvol] = useState(null);
  const [message, setMessage] = useState({ texte: '', la: false });
  const hote = useRef(null), ville = useRef(null), etiquettes = useRef({}), fiche = useRef(null), retour = useRef(null);

  const dire = useCallback(texte => setMessage({ texte, la: true }), []);
  useEffect(() => {
    if (!message.la) return;
    const m = setTimeout(() => setMessage(x => ({ ...x, la: false })), 5000);
    return () => clearTimeout(m);
  }, [message]);

  const ouvrir = useCallback(id => {
    if (!fiche.current) retour.current = document.activeElement;
    aller(id);
  }, [aller]);

  /* La ville vit hors de React : on la crée une fois, on la libère au démontage */
  useEffect(() => {
    const enListe = () => { setSans3D(true); setListe(true); dire('La vue 3D n’est pas disponible ici. Voici tous les modules en liste.'); };
    ville.current = creerVille(hote.current, {
      carte: CARTE, quartiers: MODULES, surClic: ouvrir, surSurvol: setSurvol,
      surPret: ok => { if (ok) setPrete(true); else enListe(); },
      surImage: projeter => placer(MODULES, etiquettes.current, projeter),
    });
    if (!ville.current) enListe();
    return () => { ville.current?.detruire(); ville.current = null; };
  }, [ouvrir, dire]);

  useEffect(() => { ville.current?.montrer(!liste); }, [liste]);

  /* La caméra et la moto vont au module ouvert, puis reviennent */
  const deja = useRef(false);
  useEffect(() => {
    if (module) {
      const etroit = innerWidth < 900;
      ville.current?.aller(module, etroit ? 0 : -fiche.current.offsetWidth / 2, etroit ? -innerHeight * 0.3 : 0);
      fiche.current.scrollTop = 0; fiche.current.focus({ preventScroll: true });
      deja.current = true;
    } else if (deja.current) {
      deja.current = false; ville.current?.centrer();
      if (retour.current?.isConnected) retour.current.focus({ preventScroll: true });
    }
  }, [module]);

  useEffect(() => {
    if (!module) return;
    const touche = e => { if (e.key === 'Escape') quitter(); };
    addEventListener('keydown', touche);
    return () => removeEventListener('keydown', touche);
  }, [module, quitter]);

  return (
    <div className={`app rootmap ${module ? 'ouvert' : ''} ${liste ? 'en-liste' : ''} ${prete ? 'prete' : ''}`}>
      <header className="tete">
        <div className="marque"><img src={logotype} alt="faischap.live" width="1278" height="317" /><h1>Root<i>map</i></h1><p>Les {MODULES.length} modules de FaisChap. Touche un module pour lire sa description.</p></div>
        <div className="outils">
          <a className="passage" href="./index.html">Voir FaisChap City</a>
          <div className="bascule" role="group" aria-label="Affichage">
            <button id="vue-3d" aria-pressed={!liste} disabled={sans3D} onClick={() => setListe(false)}>Vue 3D</button>
            <button id="vue-liste" aria-pressed={liste} onClick={() => setListe(true)}>Liste</button>
          </div>
        </div>
      </header>

      <main>
        <div id="ville" ref={hote} aria-hidden="true" />
        {!prete && !liste && <p className="attente" role="status">La carte se construit…</p>}
        <nav id="etiquettes" aria-label="Modules">{MODULES.map(m => (
          <button key={m.id} id={`et-${m.id}`} ref={e => { etiquettes.current[m.id] = e; }} className={survol === m.id ? 'survol' : ''} aria-label={`Module ${m.numero}, ${m.nom}`}
            onClick={() => ouvrir(m.id)} onPointerEnter={() => ville.current?.survoler(m.id)} onPointerLeave={() => ville.current?.survoler(null)}>
            <span className="num">{m.numero}</span><span className="nom"><b>{m.etiquette || m.nom}</b></span>
          </button>
        ))}</nav>
        {/* Sur téléphone, les bâtiments ne portent que leur numéro : les noms sont ici */}
        {!liste && <nav className="fil" aria-label="Noms des modules">{MODULES.map(m => <button key={m.id} onClick={() => ouvrir(m.id)}><span className="num">{m.numero}</span>{m.court}</button>)}</nav>}
        {liste && <section id="liste" aria-label="Tous les modules">{MODULES.map(m => (
          <div key={m.id}><h2><button onClick={() => ouvrir(m.id)}><span className="num">{m.numero}</span>{m.nom}</button></h2><p>{m.phrase}</p><Fonctions module={m} /></div>
        ))}</section>}
      </main>

      <div className="commandes" role="group" aria-label="Commandes de la carte">
        {COMMANDES.map(([nom, label, agir]) => <button key={nom} data-cmd={nom} aria-label={label} title={label} onClick={() => ville.current && agir(ville.current)}><Icone nom={nom} /></button>)}
        <button data-cmd="aide" aria-label="Aide" title="Aide" onClick={() => dire(AIDE)}><Icone nom="aide" /></button>
      </div>

      {module && <Fiche ref={fiche} {...{ module, aller, quitter }} />}
      <div id="toast" role="status" className={message.la ? 'la' : ''}>{message.texte}</div>
    </div>
  );
}

/** Fonctions d'un module, séparées par des filets */
function Fonctions({ module }) {
  return <ul className="fonctions">{module.fonctions.map(f => <li key={f.nom}>{f.nom}{f.aConfirmer && <em>À confirmer</em>}</li>)}</ul>;
}

/** Panneau de droite : la description du module, et le passage au voisin */
function Fiche({ ref, module, aller, quitter }) {
  const i = MODULES.indexOf(module), voisin = d => MODULES[(i + d + MODULES.length) % MODULES.length];
  return (
    <aside id="panneau" className="fiche" ref={ref} tabIndex={-1} aria-label={`Module ${module.nom}`}>
      <button className="croix" onClick={quitter} aria-label="Revenir à la carte"><Icone nom="fermer" /></button>
      <div key={module.id} className="contenu">
        <strong className="grand" aria-hidden="true">{module.numero}</strong>
        <h2>{module.nom}</h2>
        <p className="chapo">{module.phrase}</p>
        <h3>{module.fonctions.length} fonctions</h3>
        <Fonctions module={module} />
        {module.note && <p className="note">{module.note}</p>}
      </div>
      <nav className="voisins" aria-label="Autres modules">{[[-1, 'Précédent'], [1, 'Suivant']].map(([d, mot]) => <button key={d} onClick={() => aller(voisin(d).id)}><small>{mot}</small>{voisin(d).etiquette || voisin(d).nom}</button>)}</nav>
    </aside>
  );
}
