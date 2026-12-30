# FaisChap City

Guide interactif de FaisChap : une ville 3D, un quartier par partie de l'app.

```bash
npm install
npm run dev
```

Ouvre l'adresse affichée (http://localhost:5173). Pour tester sur ton téléphone, connecté au même Wi-Fi : `npm run dev -- --host`, puis ouvre l'adresse « Network ».

| Fichier | Rôle |
|---|---|
| `src/donnees.js` | Quartiers, parcours, étapes et textes |
| `src/composants/Ecrans.jsx` | Écrans du téléphone |
| `src/ville.js` | Affichage de la ville : caméra, moto, gestes (Three.js) |
| `blender/ville.py` | Modèle de la ville et calcul de la lumière |
| `blender/faischap-city.blend` | La même ville, à ouvrir dans Blender |
| `src/App.jsx` | Assemblage de la page |
| `src/style.css` | Couleurs et mise en page |
| `rootmap.html`, `src/Rootmap.jsx`, `src/rootmap.css` | Rootmap : la carte des 11 modules |
| `src/modules.js` | Noms, descriptions et fonctions des modules |
| `blender/rootmap.py` | Bâtiments de la Rootmap |

## Modifier la ville 3D

La ville est construite par `blender/ville.py`, puis sa lumière est calculée par Cycles et enregistrée dans des textures.

```bash
blender -b --factory-startup -P blender/ville.py   # une dizaine de minutes, écrit blender/sortie/
python3 blender/publier.py                         # copie le résultat dans public/ville/
```

Pour la Rootmap (page `/rootmap.html`) :

```bash
blender -b --factory-startup -P blender/ville.py -- --carte rootmap
python3 blender/publier.py rootmap
```

Essai rapide : ajoute `-- --taille 512 --rayons 8` à la première commande.

Ce qui est changé à la main dans le fichier `.blend` est remplacé à la prochaine exécution de `ville.py`.
