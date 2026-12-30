const TRACES = {
  compte: <><circle cx="12" cy="8" r="4" /><path d="M4 21c1-5 4-7 8-7s7 2 8 7" /></>,
  live: <path d="M8 5l11 7-11 7z" />,
  marche: <path d="M5 8h14l-1 13H6zM9 8a3 3 0 0 1 6 0" />,
  boutique: <path d="M4 10v10h16V10M3 10l2-6h14l2 6zM10 20v-6h4v6" />,
  studio: <><rect x="3" y="7" width="12" height="10" /><path d="M15 11l6-3v8l-6-3" /></>,
  colis: <path d="M4 8l8-4 8 4v9l-8 4-8-4zM4 8l8 4 8-4M12 12v9" />,
  plus: <path d="M12 5v14M5 12h14" />,
  moins: <path d="M5 12h14" />,
  centrer: <><circle cx="12" cy="12" r="5" /><path d="M12 3v4M12 17v4M3 12h4M17 12h4" /></>,
  tourner: <path d="M19 12a7 7 0 1 1-2-5l2 2M19 4v5h-5" />,
  aide: <path d="M9 9a3 3 0 1 1 4 3c-1 .5-1 1-1 2M12 18v.1" />,
  fermer: <path d="M6 6l12 12M18 6L6 18" />,
  accueil: <path d="M4 11l8-7 8 7v9H4z" />,
  loupe: <><circle cx="11" cy="11" r="6" /><path d="M16 16l5 5" /></>,
  coeur: <path d="M12 20C2 13 4 5 9 5c2 0 3 2 3 2s1-2 3-2c5 0 7 8-3 15z" />,
  partager: <path d="M12 15V4M8 8l4-4 4 4M5 13v7h14v-7" />,
  lieu: <path d="M12 21s7-7 7-12a7 7 0 0 0-14 0c0 5 7 12 7 12z" />,
  telephone: <rect x="7" y="3" width="10" height="18" />,
  piece: <><rect x="3" y="6" width="18" height="12" /><path d="M7 14h4M14 10h4" /></>,
};

/** Icône au trait 1,75 px, bouts ronds */
export default function Icone({ nom }) {
  return <svg className="ico" viewBox="0 0 24 24" aria-hidden="true">{TRACES[nom]}</svg>;
}
