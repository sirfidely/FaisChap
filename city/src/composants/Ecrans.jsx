import { createContext, useContext } from 'react';
import Icone from './Icone.jsx';
import logotype from '../assets/logotype-live.png';
import monogramme from '../assets/monogramme-rouge.png';

/**
 * Écrans du téléphone (270 × 540). <Zone n="nom"> marque un élément que
 * l'étape en cours peut demander de toucher.
 * Boutiques, prénoms et prix sont des exemples.
 */
const Cible = createContext(null);

function Zone({ n, className, children }) {
  const cible = useContext(Cible);
  return <div className={className} data-cible={n && n === cible ? '' : undefined}>{children}</div>;
}

/* ---------- Briques ---------- */
const Btn = ({ n, ton = '', children }) => <Zone n={n} className={`btn ${ton}`}>{children}</Zone>;
const Champ = ({ n, label, children }) => <Zone n={n} className="champ"><small>{label}</small>{children}</Zone>;
const Ligne = ({ n, visuel, titre, sous, children }) => (
  <Zone n={n} className="ligne">{visuel && <i>{visuel}</i>}<div><b>{titre}</b><small>{sous}</small></div>{children}</Zone>
);
const Live = () => <span className="b-live">LIVE</span>;
const Verifie = () => <span className="verifie">Vérifié</span>;
const Page = ({ titre, bas, children }) => <div className="e"><h3>{titre}</h3><div className="corps">{children}</div>{bas}</div>;
const Feuille = ({ titre, children }) => <><div className="ombre" /><div className="feuille"><h3>{titre}</h3>{children}</div></>;

const Robe = () => <svg viewBox="0 0 60 60"><path fill="#7A3A42" d="M22 8l4 5h8l4-5 6 8-6 10 9 26H13l9-26-6-10z" /><path stroke="#FFE1DD" strokeWidth="2" d="M21 28h18M18 40h24" /></svg>;
const Sac = () => <svg viewBox="0 0 60 60"><path fill="none" stroke="#3A0610" strokeWidth="4" d="M20 26c0-18 20-18 20 0" /><path fill="#E8A9A6" d="M12 24h36l4 28H8z" /><path fill="#3A0610" d="M26 30h8v8h-8z" /></svg>;

/** Vendeuse dessinée en aplats de la charte, avec sa lampe annulaire */
const Scene = ({ haut = '#E8A9A6', fond = '#5A1420' }) => (
  <svg className="scene" viewBox="0 0 270 540" preserveAspectRatio="xMidYMid slice">
    <path fill={fond} d="M0 0h270v540H0z" /><path fill="#3A0610" d="M0 400h270v140H0z" />
    <path stroke="#E8A9A6" strokeWidth="4" d="M0 110h270" />
    <path fill="#7A3A42" d="M10 114h42l8 130H4z" /><path fill="#E8A9A6" d="M66 114h36l6 104H60z" /><path fill="#3A0610" d="M214 114h42l8 140h-58z" />
    <circle cx="140" cy="205" r="82" fill="none" stroke="#FFE1DD" strokeWidth="9" />
    <path fill="#3A0610" d="M122 240h36v50h-36z" /><ellipse cx="140" cy="212" rx="34" ry="42" fill="#3A0610" />
    <path fill={haut} d="M98 196c-6-52 26-66 50-60 30-10 44 26 32 60-26-20-56-20-82 0z" /><circle cx="168" cy="140" r="17" fill={haut} />
    <path d="M126 230q14 12 28 0" stroke="#FFE1DD" strokeWidth="4" fill="none" strokeLinecap="round" /><circle cx="127" cy="211" r="3" fill="#FFE1DD" /><circle cx="153" cy="211" r="3" fill="#FFE1DD" />
    <path fill={haut} d="M62 420c0-90 20-130 60-138q18 16 36 0c42 8 62 48 62 138z" /><path fill="#FFF1EF" d="M122 282q18 16 36 0l-18 40z" />
  </svg>
);

const ONGLETS = [['Accueil', 'accueil'], ['Explorer', 'loupe'], ['Vendre'], ['Achats', 'marche'], ['Profil', 'compte']];
const Onglets = ({ actif }) => (
  <div className="onglets">{ONGLETS.map(([nom, icone]) => icone
    ? <div key={nom} className={nom === actif ? 'on' : ''}><Icone nom={icone} />{nom}</div>
    : <Zone key={nom} n="vendre" className="v"><em />{nom}</Zone>)}</div>
);

/* ---------- Live : côté spectateur et côté vendeur ---------- */
const Direct = ({ hote, children }) => (
  <div className="e antenne"><Scene /><div className="voile" />
    <div className="l-haut"><b className="av">K</b><div><b>Maison Kady</b><Verifie /></div>
      {hote ? <Btn n="terminer" ton="mini clair">Terminer</Btn> : <Btn n="suivre" ton="mini">Suivre</Btn>}</div>
    <div className="l-badges"><Live /><span className="vues">128 spectateurs</span></div>
    {children}
  </div>
);
const LiveSpectateur = ({ children }) => (
  <Direct>
    <div className="l-actions">
      <Zone n="aimer"><Icone nom="coeur" />J'aime</Zone><Zone n="partager"><Icone nom="partager" />Partager</Zone><Zone n="produits"><Icone nom="marche" />Produits</Zone>
    </div>
    <div className="l-bas">
      <p><b>Aïcha</b> Tu as du M ?</p><p><b>Yao</b> Très joli tissu</p>
      <Zone n="epingle" className="epingle"><i><Robe /></i><div>Robe en pagne<strong>15 000 <s>FCFA</s></strong></div><Btn n="commander">Commander</Btn></Zone>
      <Zone n="commenter" className="saisie">Commenter…</Zone>
    </div>
    {children}
  </Direct>
);
const LiveVendeur = ({ vente }) => (
  <Direct hote>
    <div className="l-bas">
      {vente ? <Zone n="commandes" className="recus"><span>Fatou vient de commander</span><span>Yao vient de commander</span><b>2 commandes reçues</b></Zone>
        : <p><b>Aïcha</b> Montre la robe !</p>}
      <div className="regie">
        <Ligne visuel={<Robe />} titre="Robe en pagne" sous="15 000 FCFA">{vente ? <span className="tag">À l'écran</span> : <Btn n="epingler" ton="mini">Présenter</Btn>}</Ligne>
        <Ligne visuel={<Sac />} titre="Sac assorti" sous="9 000 FCFA" />
      </div>
    </div>
  </Direct>
);

/** Vidéo produit du fil : l'article, son prix, la discussion et « Commander » */
const Video = ({ children }) => (
  <div className="e antenne"><Scene fond="#7A3A42" /><div className="voile" />
    <div className="l-haut"><b className="av">K</b><div><b>Maison Kady</b><Verifie /></div><Btn ton="mini">Suivre</Btn></div>
    <Zone n="video" className="lecture"><em /></Zone>
    <div className="l-actions"><div><Icone nom="coeur" />J'aime</div><div><Icone nom="partager" />Partager</div></div>
    <div className="l-bas">
      <Zone n="question" className="causerie"><p><b>Toi</b> Tu as du M ?</p><p><b>Maison Kady</b> Oui, il en reste !</p><div className="saisie">Pose ta question…</div></Zone>
      <div className="epingle"><i><Robe /></i><div>Robe en pagne<strong>15 000 <s>FCFA</s></strong></div><Btn n="commander">Commander</Btn></div>
    </div>
    {children}
  </div>
);

/** Code QR décoratif : trois repères et un semis fixe */
const Qr = () => {
  const repere = (x, y) => <g key={`${x}-${y}`}><path d={`M${x} ${y}h7v7h-7z`} /><path fill="#fff" d={`M${x + 1} ${y + 1}h5v5h-5z`} /><path d={`M${x + 2} ${y + 2}h3v3h-3z`} /></g>;
  const points = [];
  for (let y = 0; y < 21; y++) for (let x = 0; x < 21; x++) {
    const coin = (x < 8 && y < 8) || (x > 12 && y < 8) || (x < 8 && y > 12);
    if (!coin && (x * 7 + y * 11 + x * y * 3) % 5 < 2) points.push(`M${x} ${y}h1v1h-1z`);
  }
  return <svg className="qr" viewBox="-1 -1 23 23" fill="#3A0610"><path fill="#fff" d="M-1-1h23v23h-23z" /><path d={points.join('')} />{repere(0, 0)}{repere(14, 0)}{repere(0, 14)}</svg>;
};

const ETATS = ['Commandée', 'Préparée', 'En route', 'Reçue et payée'];
/** Suivi d'une commande : rang = état en cours, 4 = terminé */
const Suivi = ({ rang, children }) => (
  <Page titre="Ta commande" bas={<Onglets actif="Achats" />}>
    <Ligne visuel={<Robe />} titre="Robe en pagne, M" sous="Maison Kady" />
    <Zone n="etats"><ol className="etats">{ETATS.map((e, i) => <li key={e} className={i < rang ? 'ok' : i === rang ? 'ici' : ''}>{e}</li>)}</ol></Zone>
    {children}
  </Page>
);
const Total = () => <>
  <dl><dt>Robe en pagne, M</dt><dd>15 000 F</dd></dl><dl><dt>Livraison express</dt><dd>2 000 F</dd></dl><dl className="total"><dt>Total</dt><dd>17 000 F</dd></dl>
</>;
const THEMES = ['Mode', 'Beauté', 'Téléphones et tech', 'Maison et déco', 'Alimentation', 'Enfants et bébé', 'Sport et bien-être', 'Électroménager', 'Auto et moto', 'Artisanat'];

/* ---------- Un composant par écran cité dans donnees.js ---------- */
export const ECRANS = {
  /* Compte */
  tel: () => <Page titre="Ton numéro de téléphone" bas={<Btn n="recevoir">Recevoir mon code</Btn>}><Champ n="numero" label="Téléphone">+225 07 00 00 00 00</Champ><p>On t'envoie un code par SMS.</p></Page>,
  code: () => <Page titre="Entre ton code" bas={<Btn>Vérifier mon code</Btn>}><Zone n="code" className="cases"><b>4</b><b>8</b><b>2</b><b>7</b></Zone><p>Envoyé au +225 07 00 00 00 00</p></Page>,
  themes: () => <Page titre="Qu'est-ce qui te fait envie ?" bas={<Btn>Voir mon fil</Btn>}><Zone n="themes" className="puces">{THEMES.map((t, i) => <b key={t} className={i < 3 ? 'on' : ''}>{t}</b>)}</Zone></Page>,
  profil: () => (
    <Page titre="Bonjour Fatou" bas={<Onglets actif="Profil" />}>
      <Ligne visuel={<Icone nom="lieu" />} titre="Mes adresses" sous="Commune et quartier" />
      <Ligne visuel={<Icone nom="coeur" />} titre="Mes thèmes" sous="Mode, Beauté, Téléphones" />
      <Ligne n="vendeur" visuel={<Icone nom="boutique" />} titre="Espace vendeur" sous="Vendre avec ce compte" />
    </Page>
  ),

  /* Découvrir et commander */
  accueil: () => (
    <div className="e"><img className="logo" src={logotype} alt="" /><div className="cherche">Rechercher un produit, une boutique…</div>
      <h4>En direct maintenant</h4>
      <div className="mosaique">
        <Zone n="live"><Scene /><div className="voile" /><Live /><p><b>Maison Kady</b>Mode</p></Zone>
        <div><Scene haut="#7A3A42" fond="#E8A9A6" /><div className="voile" /><Live /><p><b>Awa Beauté</b>Beauté</p></div>
      </div>
      <Onglets actif="Accueil" />
    </div>
  ),
  fil: () => <Video />,
  live: () => <LiveSpectateur />,
  lieu: () => <Video><Feuille titre="Où te livrer ?"><Zone n="commune" className="pile"><Champ label="Commune">Cocody</Champ><Champ label="Quartier">Angré</Champ></Zone><Btn>Voir les livraisons</Btn></Feuille></Video>,
  livraison: () => (
    <Video><Feuille titre="Quand veux-tu ton colis ?">
      <Zone n="choix" className="modes"><div className="on"><b>Express</b><small>5 heures maximum</small><strong>2 000 F</strong></div><div><b>Reporté</b><small>1 à 2 jours</small><strong>1 000 F</strong></div></Zone>
      <Btn>Choisir l'express</Btn>
    </Feuille></Video>
  ),
  recap: () => <Video><Feuille titre="Ta commande"><Zone n="montant" className="pile"><Total /></Zone><p>À payer à la réception, avec GeniusPay.</p><Btn n="confirmer">Confirmer ma commande</Btn></Feuille></Video>,
  confirmee: () => <Video><Feuille titre="C'est commandé."><p>Maison Kady prépare ton colis. Livraison à Cocody, Angré, dans 5 heures maximum.</p><Btn ton="vert">Commande confirmée</Btn></Feuille></Video>,

  /* Boutique et catalogue */
  verif: () => <Page titre="Vérifie ta boutique" bas={<Btn>Envoyer mon dossier</Btn>}><Ligne n="piece" visuel={<Icone nom="piece" />} titre="Pièce d'identité" sous="Ajouter une photo" /><Ligne visuel={<Icone nom="boutique" />} titre="Ma boutique" sous="Nom et description" /><Ligne visuel={<Icone nom="lieu" />} titre="Adresse de retrait" sous="Où prendre les colis" /></Page>,
  creation: () => <Page titre="Ta boutique" bas={<Btn>Ouvrir ma boutique</Btn>}><Zone n="nom" className="pile"><Champ label="Nom">Maison Kady</Champ><Champ label="Description">Robes et sacs en pagne</Champ></Zone><Champ n="retrait" label="Adresse de retrait">Treichville, Avenue 8</Champ></Page>,
  article: () => (
    <Page titre="Nouvel article" bas={<Btn n="ajouter">Ajouter le bouton Commander</Btn>}>
      <Zone n="photos" className="photos"><i><Robe /></i><i>+</i></Zone><Champ label="Titre">Robe en pagne</Champ>
      <div className="deux"><Champ n="prix" label="Prix">15 000 FCFA</Champ><Champ n="stock" label="Stock">8</Champ></div><Champ label="Description">Coupe évasée, tissu wax</Champ><div className="puces"><b className="on">Neuf</b><b>Occasion</b></div>
    </Page>
  ),
  bouton: () => (
    <Page titre="Aperçu de ton article" bas={<Btn n="publier">Publier l'article</Btn>}>
      <div className="photo"><Robe /></div><strong className="prix">15 000 <s>FCFA</s></strong><Btn>Commander</Btn>
      <div className="ligne"><div><b>Bouton « Commander »</b><small>Ajouté à cet article</small></div><span className="ok-r" /></div>
    </Page>
  ),
  fiche: () => <Page titre="Robe en pagne" bas={<Btn n="commander">Commander</Btn>}><div className="photo"><Robe /></div><strong className="prix">15 000 <s>FCFA</s></strong><div className="bloc"><b>Neuf · Tailles S, M, L</b><small>Vendu par Maison Kady</small><Verifie /></div></Page>,
  catalogue: () => <Page titre="Mes articles" bas={<Btn>Ajouter un article</Btn>}><Ligne n="article" visuel={<Robe />} titre="Robe en pagne" sous="15 000 F · 2 en stock" /><Ligne visuel={<Sac />} titre="Sac assorti" sous="9 000 F · 5 en stock" /></Page>,
  modifier: () => <Page titre="Robe en pagne" bas={<Btn n="enregistrer">Enregistrer</Btn>}><div className="photos"><i><Robe /></i><i>+</i></div><div className="deux"><Champ label="Prix">15 000 FCFA</Champ><Champ n="stock" label="Stock">12</Champ></div><Champ label="Description">Coupe évasée, tissu wax</Champ></Page>,

  /* Studio */
  tournage: () => <div className="e antenne"><Scene fond="#7A3A42" /><div className="voile" /><div className="l-haut"><b>Nouvelle vidéo</b></div><Zone n="filmer" className="filmer" /></div>,
  lier: () => <Page titre="Ta vidéo" bas={<Btn n="publier">Publier la vidéo</Btn>}><div className="apercu"><Scene fond="#7A3A42" /></div><b>Quel article montres-tu ?</b><Ligne n="lier" visuel={<Robe />} titre="Robe en pagne" sous="15 000 F"><span className="ok-r" /></Ligne><Ligne visuel={<Sac />} titre="Sac assorti" sous="9 000 F" /></Page>,
  prep: () => (
    <Page titre="Ton live" bas={<Btn n="lancer">Lancer mon live</Btn>}>
      <Champ label="Titre">Nouveautés en pagne</Champ>
      <Zone n="articles"><Ligne visuel={<Robe />} titre="Robe en pagne" sous="8 en stock"><span className="ok-r" /></Ligne><Ligne visuel={<Sac />} titre="Sac assorti" sous="5 en stock"><span className="ok-r" /></Ligne></Zone>
    </Page>
  ),
  hote: () => <LiveVendeur />,
  hotevente: () => <LiveVendeur vente />,

  /* Commandes, livraison, paiement à la réception */
  achats: () => <Page titre="Tes achats" bas={<Onglets actif="Achats" />}><Ligne n="commande" visuel={<Robe />} titre="Robe en pagne" sous="En route" /></Page>,
  suivi: () => <Suivi rang={2}><div className="bloc"><b>Livraison express</b><small>Cocody, Angré</small></div></Suivi>,
  avant: () => <Suivi rang={1}><Btn n="annuler" ton="trait">Annuler ma commande</Btn></Suivi>,
  livre: () => <Suivi rang={4}><div className="bravo">Reçue et payée</div><Btn n="retour" ton="trait">Demander un retour</Btn></Suivi>,
  scan: () => <div className="e antenne centre"><h3>Scanne ton colis</h3><Zone n="qr" className="viseur"><Qr /></Zone><p>Place le code dans le cadre.</p></div>,
  payer: () => <Page titre="Ton colis est là" bas={<Btn n="payer">Payer 17 000 FCFA</Btn>}><div className="feuille-in"><Total /></div><p>Paiement avec GeniusPay.</p></Page>,
  commandes: () => <Page titre="Mes commandes"><Ligne n="nouvelle" visuel={<Robe />} titre="Fatou · Robe, M" sous="Cocody · Express"><span className="tag">Nouvelle</span></Ligne><Ligne visuel={<Sac />} titre="Yao · Sac assorti" sous="Yopougon · Reporté" /></Page>,
  envoi: () => <Page titre="Commande de Fatou"><Ligne n="preparer" visuel={<Robe />} titre="Robe en pagne, M" sous="Cocody, Angré · Express" /><Zone n="qr" className="etiquette"><Qr /><b>Code QR à coller sur le colis</b></Zone></Page>,
  remise: () => <Page titre="Commande de Fatou"><Zone n="livreur" className="etiquette"><Qr /><b>Le livreur scanne ce code</b></Zone><div className="bravo">Colis remis, suivi lancé</div></Page>,
  releve: () => <Page titre="Mes ventes"><div className="chiffres"><div><strong>15 000 <s>FCFA</s></strong>de ventes</div></div><Ligne n="verse" visuel={<Robe />} titre="Commande de Fatou" sous="Réception confirmée"><span className="verifie">Versé</span></Ligne><Ligne visuel={<Sac />} titre="Commande de Yao" sous="En route" /></Page>,
  retour: () => <Page titre="Qu'est-ce qui ne va pas ?" bas={<Btn n="envoyer">Envoyer ma demande</Btn>}><Zone n="motif" className="choix"><b className="on">Mauvaise taille</b><b>Article abîmé</b><b>Pas le bon produit</b></Zone></Page>,
};

/** Affiche un écran et entoure l'élément à toucher */
export default function Ecran({ nom, cible }) {
  const Contenu = ECRANS[nom];
  return <Cible.Provider value={cible}><Contenu /></Cible.Provider>;
}
