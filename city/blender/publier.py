"""Convertit les lumières calculées en WebP et copie la carte dans public/. Usage : python3 blender/publier.py [ville|rootmap] [dossier]"""
import sys, shutil, pathlib, hashlib
from PIL import Image
ici = pathlib.Path(__file__).parent
carte = sys.argv[1] if len(sys.argv) > 1 else 'ville'
src = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ici / ('sortie' if carte == 'ville' else f'sortie-{carte}')
but = ici.parent / 'public' / carte; but.mkdir(parents=True, exist_ok=True)
for p in sorted(src.glob('*.png')): Image.open(p).convert('RGB').save(but / f'{p.stem}.webp', quality=86, method=5)
shutil.copy(src / 'ville.glb', but / 'ville.glb')
# Empreinte ajoutée aux adresses : le navigateur ne mélange jamais deux versions de la ville
h = hashlib.md5(b''.join(p.read_bytes() for p in sorted(but.iterdir()))).hexdigest()[:8]
(ici.parent / 'src' / f'{carte}-version.js').write_text(f"/** Écrit par blender/publier.py */\nexport default '{h}';\n")
print(sum(f.stat().st_size for f in but.iterdir()) // 1024, 'Ko')
