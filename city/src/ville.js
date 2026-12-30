import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import VERSION from './ville-version.js';

/** Carte de FaisChap City. route : demi-largeur et demi-profondeur de la boucle de la moto ; cadre : largeur visible (téléphone, ordinateur) et hauteur */
const CITY = { dossier: 'ville', version: VERSION, route: [6, 6], cadre: [53, 60, 52], ombre: [64, 64], decale: 70 };
const BASE = import.meta.env.BASE_URL;
const VERTS = ['parc1', 'parc2', 'centre'];
const borne = (n, a, b) => Math.max(a, Math.min(b, n));
const doux = k => 1 - (1 - k) ** 3;
const rebond = k => 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2;

/**
 * La ville 3D, modélisée et éclairée dans Blender (voir blender/ville.py).
 * La lumière est déjà dans les textures : aucun calcul d'ombre dans le navigateur.
 * Rendu à la demande : rien ne tourne au repos.
 * Renvoie null si la 3D n'est pas disponible ; surPret(false) si le modèle ne charge pas.
 */
export function creerVille(hote, { carte = CITY, quartiers, surClic, surSurvol, surImage, surPret }) {
  let rendu;
  try { rendu = new THREE.WebGLRenderer({ antialias: true, alpha: true }); } catch { return null; }
  const calme = matchMedia('(prefers-reduced-motion: reduce)');
  const souris = matchMedia('(hover: hover) and (pointer: fine)');
  rendu.setPixelRatio(Math.min(devicePixelRatio, 2));
  hote.append(rendu.domElement);
  const monde = new THREE.Scene();
  const FOV = 17; // focale longue : presque isométrique, avec un peu de fuite
  const camera = new THREE.PerspectiveCamera(FOV, 1, 1, 900);
  const jetables = [];
  const garde = x => { jetables.push(x); return x; };

  /* ---------- Matière : couleur des sommets × lumière de Blender, + voile ---------- */
  function matiere(lumiere) {
    const m = garde(new THREE.MeshBasicMaterial({ map: lumiere, vertexColors: true }));
    m.userData.voile = { value: 0 };
    m.onBeforeCompile = s => {
      s.uniforms.voile = m.userData.voile;
      s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float voile;\nvoid main() {')
        // Éclaircit les ombres sans toucher aux zones en pleine lumière
        .replace('#include <map_fragment>', 'diffuseColor.rgb *= pow(texture2D(map, vMapUv).rgb, vec3(.68));')
        // Le voile rapproche un quartier de la couleur de la page (blush-50)
        .replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, vec3(1.0, .877, .863), voile);\n#include <opaque_fragment>');
    };
    return m;
  }

  /** Tache d'ombre dégradée, sous le plateau et sous la moto */
  function ombre(l, p, force) {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, `rgba(58,6,16,${force})`); g.addColorStop(.55, `rgba(58,6,16,${force * .6})`); g.addColorStop(1, 'rgba(58,6,16,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const t = garde(new THREE.CanvasTexture(c)); t.colorSpace = THREE.SRGBColorSpace;
    const o = new THREE.Mesh(garde(new THREE.PlaneGeometry(l, p)), garde(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })));
    o.rotation.x = -Math.PI / 2; return o;
  }
  const sol = ombre(...carte.ombre, .26); sol.position.y = -3.4; sol.visible = false; monde.add(sol);

  /* ---------- Moto : suit la boucle de routes |x| = A ou |z| = B ---------- */
  const moto = new THREE.Group(); moto.visible = false; monde.add(moto);
  const om = ombre(3.4, 2, .5); om.position.y = .03; moto.add(om);
  const [A, B] = carte.route, TOUR = 4 * (A + B);
  const point = s => { s = ((s % TOUR) + TOUR) % TOUR;
    if (s < 2 * A) return [-A + s, B];
    if ((s -= 2 * A) < 2 * B) return [A, B - s];
    if ((s -= 2 * B) < 2 * A) return [A - s, -B];
    return [-A, -B + s - 2 * A]; };
  /** Arrêt de la moto : l'endroit de la boucle le plus proche du quartier */
  const arret = q => { let mieux = 0, d = Infinity; for (let s = 0; s < TOUR; s++) { const [x, z] = point(s), e = Math.hypot(x - q.x, z - q.z); if (e < d) { d = e; mieux = s; } } return mieux; };
  let place = A;
  const garer = (s, sens = 1) => {
    place = s;
    const [ax, az] = point(s - 1.1), [bx, bz] = point(s + 1.1); // moyenne : les virages s'arrondissent
    moto.position.set((ax + bx) / 2, .06, (az + bz) / 2);
    moto.rotation.y = Math.atan2(-(bz - az) * sens, (bx - ax) * sens);
  };
  garer(A);

  /* ---------- Caméra ---------- */
  const depart = { az: Math.PI / 4, el: .6, zoom: 1, x: 0, z: 0, ox: 0, oy: 30 };
  const vue = { ...depart }, penche = { x: 0, y: 0, bx: 0, by: 0 };
  /* Sur grand écran, la ville se décale pour laisser la place aux cartes de gauche */
  const accueil = () => ({ ...depart, ox: L > 899 ? carte.decale : 0 });
  let L = 1, H = 1, trajets = [], survole = null, image = 0, visible = true, mort = false, choisi = null;
  const ilots = [], matieres = {};
  const cadrer = () => {
    const ppu = Math.min(L / carte.cadre[L < 700 ? 0 : 1], H / carte.cadre[2]) * vue.zoom;
    const r = H / ppu / 2 / Math.tan(FOV * Math.PI / 360), el = vue.el + penche.y, az = vue.az + penche.x, p = Math.cos(el) * r;
    camera.aspect = L / H; camera.near = Math.max(1, r - 60); camera.far = r + 90;
    camera.setViewOffset(L, H, -vue.ox, -vue.oy, L, H);
    camera.position.set(vue.x + Math.sin(az) * p, Math.sin(el) * r, vue.z + Math.cos(az) * p);
    camera.lookAt(vue.x, 0, vue.z); camera.updateMatrixWorld();
  };
  const v = new THREE.Vector3();
  const projeter = (x, y, z) => { v.set(x, y, z).project(camera); return [(v.x + 1) / 2 * L, (1 - v.y) / 2 * H]; };

  const demander = () => { if (!image && visible && !mort) image = requestAnimationFrame(boucle); };
  /* Rapprochement progressif, à la même vitesse sur un écran lent ou rapide */
  let avant = 0, pas60 = 1;
  const vers = (de, but, k, seuil) => Math.abs(but - de) < seuil ? but : de + (but - de) * (calme.matches ? 1 : 1 - (1 - k) ** pas60);
  function boucle(t) {
    image = 0; pas60 = borne((t - avant) / 16.7, .5, 30); avant = t;
    trajets = trajets.filter(a => { a.t0 ??= t; const k = a.duree ? borne((t - a.t0 - (a.attente || 0)) / a.duree, 0, 1) : 1; a.pas(k); return k < 1; });
    let bouge = false;
    for (const i of ilots) {
      const haut = vers(i.haut, i.id && i.id === survole && !choisi ? .9 : 0, .18, .005), voile = vers(i.m.userData.voile.value, choisi && i.id !== choisi ? (i.sol ? .3 : .55) : 0, .1, .005);
      if (haut !== i.haut || voile !== i.m.userData.voile.value) bouge = true;
      i.haut = haut; i.g.position.y = haut; i.m.userData.voile.value = voile;
    }
    const nx = vers(penche.x, choisi ? 0 : penche.bx, .08, .0004), ny = vers(penche.y, choisi ? 0 : penche.by, .08, .0004);
    if (nx !== penche.x || ny !== penche.y) bouge = true;
    penche.x = nx; penche.y = ny;
    cadrer(); rendu.render(monde, camera); surImage(projeter);
    if (bouge || trajets.length) demander();
  }
  const animer = (cle, duree, pas, attente) => { trajets = trajets.filter(a => a.cle !== cle); trajets.push({ cle, duree: calme.matches ? 0 : duree, pas, attente: calme.matches ? 0 : attente }); demander(); };
  const viser = (but, duree = 1000) => { const de = { ...vue }; animer('vue', duree, k => { k = doux(k); for (const c in but) vue[c] = de[c] + (but[c] - de[c]) * k; }); };

  /* ---------- Chargement du modèle Blender ---------- */
  const draco = new DRACOLoader().setDecoderPath(`${BASE}draco/`);
  const images = new THREE.TextureLoader();
  const lumiere = async nom => {
    const t = await images.loadAsync(`${BASE}${carte.dossier}/${nom}.webp?v=${carte.version}`);
    if (mort) { t.dispose(); return t; }
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return garde(t);
  };
  const boiteZone = garde(new THREE.BoxGeometry(1, 1, 1)), invisible = garde(new THREE.MeshBasicMaterial({ visible: false }));
  async function charger() {
    const { scene } = await new GLTFLoader().setDRACOLoader(draco).loadAsync(`${BASE}${carte.dossier}/ville.glb?v=${carte.version}`);
    const noeuds = [...scene.children];
    const textures = await Promise.all(noeuds.map(n => lumiere(n.name)));
    draco.dispose();
    if (mort) return noeuds.forEach(n => n.geometry.dispose());
    noeuds.forEach((n, i) => {
      garde(n.geometry); n.material = matieres[n.name] = matiere(textures[i]);
      if (n.name === 'moto') { n.position.set(0, 0, 0); moto.add(n); return; }
      monde.add(n);
      const q = quartiers.find(x => x.id === n.name), ilot = { id: q?.id, g: n, m: n.material, haut: 0, sol: n.name === 'socle' };
      if (q) {
        ilot.zone = new THREE.Mesh(boiteZone, invisible); ilot.zone.scale.set(10, q.h * .75, 10); ilot.zone.position.y = q.h * .375; ilot.zone.userData.id = q.id; n.add(ilot.zone);
      }
      ilots.push(ilot);
    });
    moto.visible = sol.visible = true;
    if (!choisi) Object.assign(vue, accueil());
    /* Entrée, une seule fois : la caméra descend et les quartiers sortent du sol, du fond vers nous */
    if (!calme.matches) {
      if (!choisi) { Object.assign(vue, { az: depart.az - .9, el: 1.05, zoom: .72 }); viser(accueil(), 2200); }
      const loin = i => i.g.position.x + i.g.position.z;
      ilots.filter(i => !i.sol).sort((a, b) => loin(a) - loin(b)).forEach((i, n) => { i.g.scale.y = .001; animer(`entree-${i.g.name}`, 850, k => { i.g.scale.y = Math.max(.001, VERTS.includes(i.g.name) ? doux(k) : rebond(k)); }, 250 + 95 * n); });
      moto.scale.setScalar(.001); animer('entree-moto', 500, k => moto.scale.setScalar(Math.max(.001, rebond(k))), 1250);
    }
    surPret(true); demander();
  }
  charger().catch(e => { if (!mort) { console.warn('Ville 3D :', e); surPret(false); } });

  /* ---------- Gestes : glisser pour tourner, molette ou pincer pour zoomer ---------- */
  const el = rendu.domElement, doigts = new Map(), rayon = new THREE.Raycaster(), ptr = new THREE.Vector2();
  let trace = 0, ecart = 0;
  const quartierSous = e => {
    const r = el.getBoundingClientRect(); ptr.set((e.clientX - r.left) / L * 2 - 1, 1 - (e.clientY - r.top) / H * 2); rayon.setFromCamera(ptr, camera);
    return rayon.intersectObjects(ilots.filter(i => i.zone).map(i => i.zone))[0]?.object.userData.id || null;
  };
  el.addEventListener('pointerdown', e => { doigts.set(e.pointerId, [e.clientX, e.clientY]); trace = doigts.size > 1 ? 99 : 0; ecart = 0; el.setPointerCapture(e.pointerId); trajets = trajets.filter(a => a.cle !== 'vue'); });
  el.addEventListener('pointermove', e => {
    const p = doigts.get(e.pointerId);
    if (!p) { const id = quartierSous(e); if (id !== survole) { survole = id; el.style.cursor = id ? 'pointer' : 'grab'; surSurvol(id); demander(); } return; }
    const dx = e.clientX - p[0], dy = e.clientY - p[1];
    doigts.set(e.pointerId, [e.clientX, e.clientY]); trace += Math.abs(dx) + Math.abs(dy);
    if (doigts.size === 2) { const [a, b] = [...doigts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (ecart) vue.zoom = borne(vue.zoom * d / ecart, .7, 4); ecart = d; }
    else if (trace > 6) { vue.az -= dx * .006; vue.el = borne(vue.el + dy * .004, .3, 1.25); }
    demander();
  });
  const lacher = e => { if (doigts.delete(e.pointerId) && e.type === 'pointerup' && trace <= 6) { const id = quartierSous(e); if (id) surClic(id); } ecart = 0; };
  el.addEventListener('pointerup', lacher); el.addEventListener('pointercancel', lacher);
  el.addEventListener('pointerleave', () => { if (survole) { survole = null; surSurvol(null); demander(); } });
  el.addEventListener('wheel', e => { e.preventDefault(); vue.zoom = borne(vue.zoom * Math.exp(-e.deltaY * .0012), .7, 4); demander(); }, { passive: false });
  /* À la souris, la ville penche légèrement vers le curseur : on sent le volume */
  const pencher = e => { if (!souris.matches || calme.matches || choisi) return; penche.bx = -(e.clientX / innerWidth - .5) * .16; penche.by = (e.clientY / innerHeight - .5) * .08; demander(); };
  addEventListener('pointermove', pencher);

  const taille = new ResizeObserver(() => { L = hote.clientWidth || 1; H = hote.clientHeight || 1; rendu.setSize(L, H); demander(); });
  taille.observe(hote);

  return {
    /** Conduit la moto et la caméra au quartier ; ox/oy décalent la vue à côté du panneau */
    aller(q, ox, oy) {
      choisi = q.id;
      viser({ x: q.x, z: q.z, zoom: 2.1, el: .5, ox, oy: oy + 50 }, 1400);
      const de = place; let d = ((arret(q) - de) % TOUR + TOUR) % TOUR; if (d > TOUR / 2) d -= TOUR;
      if (d) animer('moto', 600 + Math.abs(d) * 50, k => garer(de + d * (k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2), Math.sign(d)));
    },
    centrer() { choisi = null; viser({ ...accueil(), az: Math.round((vue.az - depart.az) / (Math.PI * 2)) * Math.PI * 2 + depart.az }); },
    zoomer(f) { viser({ zoom: borne(vue.zoom * f, .7, 4) }, 300); },
    tourner() { viser({ az: vue.az + Math.PI / 2 }, 900); },
    survoler(id) { survole = id; demander(); },
    montrer(oui) { visible = oui; demander(); },
    /** Libère la carte graphique quand React démonte la page */
    detruire() {
      mort = true; cancelAnimationFrame(image); taille.disconnect(); removeEventListener('pointermove', pencher);
      jetables.forEach(x => x.dispose()); draco.dispose(); rendu.dispose(); rendu.domElement.remove();
    },
  };
}
