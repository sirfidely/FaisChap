import Icone from './Icone.jsx';
import { TOUS } from '../donnees.js';

/** Carte en bas à gauche : ce que la personne veut faire, où elle en est, et la suite */
export default function Progression({ progression, aller, surEffacer }) {
  const { but, choisir, termines, suivant, faits } = progression;
  const pc = Math.round(termines / TOUS.length * 100);
  return (
    <section id="progression" aria-label="Ta progression">
      <div className="bascule" role="group" aria-label="Ce que tu veux faire">
        {['acheter', 'vendre'].map(b => <button key={b} aria-pressed={but === b} onClick={() => choisir(b)}>Je veux {b}</button>)}
      </div>
      <div className="pc"><span>{termines} parcours sur {TOUS.length}</span><strong>{pc} %</strong></div>
      <div className="barre"><i style={{ width: `${pc}%` }} /></div>
      {suivant ? <>
        <p className="proch"><Icone nom={suivant.q.id} /><span><small>Prochaine étape</small>{suivant.nom}</span></p>
        <button className="rouge" onClick={() => aller(suivant.cle)}>{Object.keys(faits).length ? 'Continuer ma visite' : 'Commencer la visite'}</button>
      </> : <>
        <p className="proch">Tu connais toute la ville. À toi de jouer !</p>
        <button className="trait" onClick={surEffacer}>Recommencer à zéro</button>
      </>}
    </section>
  );
}
