import { useEffect, useRef, useState } from 'react';
import { TOUS } from '../donnees.js';

const plat = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

/** Champ de recherche : noms, textes des étapes et mots proches */
export default function Recherche({ aller }) {
  const [texte, setTexte] = useState('');
  const [ouvert, setOuvert] = useState(false);
  const bloc = useRef(null);
  useEffect(() => {
    const dehors = e => { if (!bloc.current?.contains(e.target)) setOuvert(false); };
    document.addEventListener('pointerdown', dehors);
    return () => document.removeEventListener('pointerdown', dehors);
  }, []);

  const t = plat(texte.trim());
  const trouves = t ? TOUS.filter(p => plat([p.nom, p.q.nom, p.mots || '', p.pourquoi, ...p.etapes.flatMap(e => e.slice(2))].join(' ')).includes(t)).slice(0, 6) : [];
  return (
    <div className="recherche" ref={bloc} onKeyDown={e => { if (e.key === 'Escape') setOuvert(false); }}>
      <input id="recherche" type="search" placeholder="Rechercher" aria-label="Rechercher un parcours" autoComplete="off" value={texte}
        onChange={e => { setTexte(e.target.value); setOuvert(true); }} onFocus={() => setOuvert(true)} />
      {ouvert && t && <div id="resultats">{trouves.length
        ? trouves.map(p => <button key={p.cle} onClick={() => { setOuvert(false); aller(p.cle); }}>{p.nom}<small>{p.q.nom}</small></button>)
        : <p>Rien pour « {texte} ». Essaie « payer » ou « live ».</p>}</div>}
    </div>
  );
}
