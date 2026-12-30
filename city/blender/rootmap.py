"""
Rootmap : la carte des 11 modules de FaisChap. Ce fichier ne se lance pas seul, ville.py le charge :

    blender -b --factory-startup -P blender/ville.py -- --carte rootmap

Il utilise les outils de ville.py (Lot, immeuble, personne…) et définit LOTS : (nom, fonction, x, z).
"""
VERT, ROUGE7 = '#0B7A47', '#B00C18'
FACE = (0, PI / 4, 0)  # tourné vers la caméra de départ
rond = lambda r, n=40: [(r * math.cos(i / n * 2 * PI), r * math.sin(i / n * 2 * PI)) for i in range(n)]

def tour(L, profil, x, y, z, coul, n=48):
    """Forme tournée : profil = [(rayon, hauteur)] de bas en haut"""
    bm = bmesh.new(); V = [[bm.verts.new((r * math.cos(i / n * 2 * PI), h, r * math.sin(i / n * 2 * PI))) for i in range(n)] for r, h in profil]
    for A, B in zip(V, V[1:]):
        for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bm.faces.new(V[0]); bm.faces.new(V[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    L.ajoute(bm, pos(x, y, z), coul)

def barre(L, p, q, r, coul): L.tube([p, q], r, coul, n=8, bouts=False)
def socle_rond(L, d): L.c(0, 0, 0, d, .22, C100, .05, seg=64); L.c(0, .22, 0, d - .5, .14, BLANC, .04, seg=64)
def coche(L, x, y, z, t, coul): L.tube([(x - t * .5, y, z), (x - t * .12, y - t * .38, z), (x + t * .55, y + t * .42, z)], t * .13, coul, n=10)

def totem(L, n):
    """Numéro du module, au coin de l'îlot le plus proche de nous"""
    with L.dans(4.45, .3, 4.45, FACE):
        L.b(0, 0, 0, .12, .5, .12, B950, .02); L.poly(rect(.92, .72, .02), .12, pos(0, .45, -.06), B950, .02); L.texte(f'{n:02d}', .36, .04, 0, .63, .08, BLANC)

def bulle(L, x, y, z, l, h, coul, a=(0, 0, 0), points=None):
    with L.dans(x, y, z, a):
        L.poly(rect(l, h, h * .3), .3, pos(0, 0, -.15), coul, .06); L.poly([(-l * .3, .08), (-l * .3 + h * .32, .08), (-l * .34, -h * .3)], .22, pos(0, 0, -.11), coul, .02)
        if points:
            for i in (-1, 0, 1): L.poly(rond(h * .1, 16), .06, pos(i * l * .24, h * .5, .15), points, .01)

def enseigne(L, t, x, y, z, l, coul=B950, a=(0, 0, 0)):
    with L.dans(x, y, z, a): L.poly(capsule(l, .6), .14, pos(0, 0, 0), coul, .04); L.texte(t, .26, .05, 0, .17, .16, BLANC)

# ---------- 1. Découverte : trois vidéos produits géantes, prix et bouton ----------
def decouverte(L):
    ilot(L)
    def video(x, z, a, l, h, fond, objet, k):
        with L.dans(x, .3, z, (0, a, 0)):
            L.b(0, 0, 0, l + .5, .3, 1.2, C100, .05); L.poly(rect(l, h, .26), .4, pos(0, .3, -.2), NUIT, .06); L.poly(rect(l - .24, h - .26, .16), .04, pos(0, .43, .2), fond, 0)
            L.poly(rond(l * .33), .05, pos(0, h * .62, .22), k, .01); objet(h * .62); 
            L.poly(capsule(l * .5, h * .062), .06, pos(-l * .16, .3 + h * .19, .23), BLANC, .02)
            L.poly(capsule(l * .78, h * .09), .12, pos(0, .3 + h * .07, .23), ROUGE, .04); lecture(L, 0, .3 + h * .09, .35, h * .05, BLANC, .04)
            for i in range(3): L.poly(rond(l * .055, 16), .06, pos(l * .38, .3 + h * (.24 + i * .085), .23), C100, .01)
    def sac(y): L.poly(arrondi([(-.62, 0), (.62, 0), (.5, 1), (-.5, 1)], .1), .28, pos(0, y - .7, .26), ROUGE, .05); L.tube([(.26 * math.cos(i / 10 * PI), y + .3 + .34 * math.sin(i / 10 * PI), .4) for i in range(11)], .06, BLANC, n=8)
    def robe(y): L.poly([(-.18, .95), (-.26, .5), (-.5, -.5), (.5, -.5), (.26, .5), (.18, .95)], .2, pos(0, y - .2, .26), C100, .04)
    def chaussure(y): L.poly(arrondi([(-.6, 0), (.62, 0), (.62, .2), (.12, .34), (-.1, .72), (-.6, .72)], .08), .26, pos(0, y - .35, .26), B950, .05); L.b(0, y - .46, .39, 1.26, .12, .3, BLANC, .03)
    video(-1.1, -1.1, PI / 4, 3.5, 6.6, B800, sac, C300); video(-3.0, 1.7, PI / 4 + .3, 2.5, 4.7, B600, robe, B800); video(1.9, -3.1, PI / 4 - .3, 2.5, 4.7, C300, chaussure, C50)
    bulle(L, 3.1, 2.0, 1.2, 1.7, 1.05, BLANC, FACE, B800); L.c(3.1, .3, 1.2, .1, 1.75, B950, 0)
    for x, z, h, f in ((.6, 2.2, C300, ROUGE), (1.7, 1.5, ROUGE, None), (1.5, 3.1, B600, C300), (-.6, 3.3, C100, B600), (2.7, 2.7, B800, C100)): personne(L, x, z, h, a=-2.4, foulard=f, bras=NUIT)
    banc(L, .2, 4.3, PI); banc(L, 4.3, 0, -PI / 2); lampadaire(L, -2.0, 4.2); lampadaire(L, 4.2, -2)
    for x, z, t in ((-4.2, -4.1, .95), (-2.6, -4.2, .8), (-4.2, -1.6, .85), (4.2, -4.1, .8), (-4.2, 4.1, .8)): arbre(L, x, z, t)

# ---------- 5. Commandes et paiements : terminal géant qui sort son reçu ----------
def commandes(L):
    ilot(L)
    with L.dans(-1.1, .3, -1.1, FACE):
        socle_rond(L, 5.6)
        with L.dans(0, .34, .2, (-.14, 0, 0)):
            L.poly(rect(3.3, 5.3, .5), 1.3, pos(0, 0, -.75), B800, .14); L.poly(rect(2.7, 1.75, .14), .06, pos(0, 3.1, .55), NUIT, .02); L.poly(rect(2.5, 1.55, .1), .05, pos(0, 3.2, .59), C50, 0)
            L.poly(rond(.52), .08, pos(0, 3.98, .63), VERT, .02); coche(L, 0, 4.0, .74, .5, BLANC)
            L.texte('GENIUSPAY', .2, .04, 0, 2.72, .57, C100)
            for i in range(3):
                for j in range(3): L.b(-.85 + i * .85, 1.22 + j * .46, .6, .66, .34, .2, C100, .05)
            for i, k in enumerate((C300, ROUGE)): L.b((-.85, .43)[i], .5, .62, (.66, 1.5)[i], .5, .24, k, .06)
            L.b(0, 5.2, -.1, 2.7, .16, .5, NUIT, .04)
            with L.dans(0, 5.2, -.1, (.1, 0, 0)):
                n = 9; L.poly([(-1.1, 0), (1.1, 0)] + [(1.1 - i * 2.2 / (2 * n), 2.35 + (.14 if i % 2 else 0)) for i in range(2 * n + 1)], .07, pos(0, 0, -.03), BLANC, 0)
                for i, l in enumerate((1.5, 1.0, 1.5, 1.2)): L.b(-.75 + l / 2 - .05, 1.9 - i * .32, .05, l, .1, .03, C300 if i else B800, 0)
                L.b(0, .5, .05, 1.6, .16, .03, ROUGE, 0)
    # Repère de l'adresse de livraison
    with L.dans(3.1, .3, .7, FACE):
        L.c(0, 0, 0, 2, .1, C300, .02); L.c(0, .1, 0, 1.3, .06, BLANC, .02); tour(L, [(.03, 0), (.35, .75), (.66, 1.35), (.78, 1.8), (.7, 2.2), (.42, 2.5), (.1, 2.6)], 0, .15, 0, B600, 32); L.poly(rond(.3), .12, pos(0, 1.98, .7), BLANC, .02)
    # Comptoir de confirmation
    with L.dans(.6, .3, 3.1, (0, .25, 0)):
        L.b(0, 0, 0, 2.8, .8, .8, BLANC, .05); L.b(0, .8, 0, 3, .1, 1, B600, .03); carton(L, -.8, .9, 0, .55, .2); L.b(.5, .9, .1, .5, .42, .08, NUIT, .02, (-.25, 0, 0)); personne(L, 0, -.75, ROUGE, foulard=C100, y=0)
        personne(L, .3, 1.0, C300, a=PI, foulard=B600, y=0, bras=NUIT)
    personne(L, 2.4, 3.6, B600, a=-2.6); personne(L, -3, 3, C300, a=1.2, foulard=ROUGE, bras=NUIT)
    for x, z, t in ((-4.2, 1.2, .8), (-4.2, 3.9, .9), (3.2, -4.0, .9), (4.2, -2.6, .75), (-4.1, -4.1, .9)): arbre(L, x, z, t)
    lampadaire(L, -1.9, 4.2); lampadaire(L, 1.7, -4.2); banc(L, -2.9, 4.2, PI)

# ---------- 6. Panier : chariot géant et trois bornes d'état ----------
def panier(L):
    ilot(L)
    with L.dans(-1.0, .3, -1.2, (0, .3, 0)):
        L.b(0, 0, 0, 6.6, .22, 4.4, C100, .06)
        for x in (-1.5, 1.5):
            for z in (-1.0, 1.0): L.c(x, .22, z, .72, .22, NUIT, .05, (PI / 2, 0, 0)); L.c(x, .22, z * 1.02, .3, .26, C300, .02, (PI / 2, 0, 0)); barre(L, (x, .6, z), (x, 1.15, z), .07, B950)
        bas, haut = (1.75, 1.05, 1.5), (2.55, 1.55, 3.7)
        niv = lambda k: tuple(bas[i] + (haut[i] - bas[i]) * k for i in range(3))
        L.b(0, 1.36, 0, 3.6, .14, 2.2, B950, .04)
        for z in (-1, 1): barre(L, (-1.9, 1.15, z), (1.9, 1.15, z), .08, B950)
        for k in (0, .33, .66, 1):
            X, Z, Y = niv(k); r = .11 if k == 1 else .06
            for s in (-1, 1): barre(L, (-X, Y, s * Z), (X, Y, s * Z), r, ROUGE); barre(L, (s * X, Y, -Z), (s * X, Y, Z), r, ROUGE)
        for i in range(10):
            u = -1 + i * 2 / 9
            for s in (-1, 1): barre(L, (u * bas[0], bas[2], s * bas[1]), (u * haut[0], haut[2], s * haut[1]), .045, ROUGE)
        for i in range(7):
            u = -1 + i / 3
            for s in (-1, 1): barre(L, (s * bas[0], bas[2], u * bas[1]), (s * haut[0], haut[2], u * haut[1]), .045, ROUGE)
        for z in (-1.3, 1.3): barre(L, (-2.5, 3.7, z), (-3.2, 4.3, z), .09, B950)
        L.tube([(-3.2, 4.3, -1.45), (-3.2, 4.3, 1.45)], .15, B950, n=12)
        carton(L, -1.0, 1.5, -.1, 1.7, .1); carton(L, .85, 1.5, .1, 1.6, -.12); carton(L, -.2, 2.85, 0, 1.45, .35); carton(L, 1.4, 2.8, -.2, 1.0, -.3); L.b(-1.55, 2.86, .2, .9, 1.5, .7, B600, .06, (0, .3, .08))
    # Validées, en cours, non validées
    for i, (x, z, k) in enumerate(((-3.0, 3.4, VERT), (0, 3.2, B600), (2.9, 1.9, ROUGE7))):
        with L.dans(x, .3, z, (0, .35, 0)):
            L.b(0, 0, 0, 1.7, .16, 1.2, C100, .03); L.c(0, .16, -.3, .14, 1.4, B950, 0); L.poly(rond(.62), .16, pos(0, 2.0, -.38), k, .04)
            if i == 0: coche(L, 0, 2.02, -.18, .62, BLANC)
            if i == 1:
                for d in (-.27, 0, .27): L.poly(rond(.09, 16), .06, pos(d, 2.0, -.22), BLANC, .01)
            if i == 2:
                for s in (-1, 1): L.tube([(-.22, 2 - s * .22, -.18), (.22, 2 + s * .22, -.18)], .075, BLANC, n=10)
            carton(L, -.35, .16, .1, .6, .1); carton(L, .4, .16, .2, .5, -.2)
    personne(L, -1.5, 3.9, C300, a=2.6, foulard=ROUGE, bras=NUIT); personne(L, 1.5, 3.4, B600, a=-2.5, foulard=C100); personne(L, 3.9, 3.0, ROUGE, a=-2.2)
    for x, z, t in ((-4.2, -4.2, .9), (4.1, -4.1, .9), (4.2, -.6, .75), (2.4, -4.2, .75)): arbre(L, x, z, t)
    lampadaire(L, 1.6, 4.3); lampadaire(L, -4.3, 1.6)

# ---------- 7. Wallet : portefeuille géant, billets et piles de pièces ----------
def wallet(L):
    ilot(L)
    with L.dans(-1.1, .3, -1.1, FACE):
        socle_rond(L, 6.4)
        with L.dans(0, .36, 0, (-.06, 0, 0)):
            for x, h, k, a in ((-.7, 4.7, C100, .07), (.5, 5.2, C300, -.05), (.1, 4.4, BLANC, 0)):
                with L.dans(x, 0, -.15 + a * 3, (0, 0, a)): L.b(0, .6, 0, 3.7, h, .1, k, .02); L.poly(rond(.42), .04, pos(0, h - .15, .05), B600, 0)
            L.b(0, 0, -.45, 5.3, 3.9, .45, B800, .2, seg=3); L.b(0, 0, .4, 5.3, 3.5, .7, B800, .24, seg=3)
            for i in range(13): L.b(-2.2 + i * .366, 3.2, .75, .22, .05, .05, C300, 0)
            L.b(1.95, 1.2, .6, 1.7, 1.1, .7, B600, .18, seg=3); L.poly(rond(.26), .1, pos(1.65, 1.75, .95), C300, .03)
            lecture(L, -1.0, 1.05, .75, 1.3, C300, .08)
    def piece(L, x, y, z, k): L.c(x, y, z, 1.15, .17, k, .04)
    for x, z, n in ((3.2, -.6, 9), (3.1, .8, 6), (2.0, 1.8, 4), (.6, 3.1, 7), (-.7, 3.4, 3)):
        for i in range(n): piece(L, x + .05 * math.sin(i * 2.3), .3 + i * .17, z + .05 * math.cos(i * 1.7), C300 if i % 2 else C100)
    with L.dans(3.1, .3, 2.7, FACE): L.poly(rond(.85), .24, pos(0, .85, -.12), C300, .05); L.poly(rond(.66), .04, pos(0, .85, .12), C100, .01); lecture(L, .04, .48, .15, .74, B600, .05)
    # Entrées et sorties d'argent
    for x, z, s, k in ((-3.9, 1.5, 1, VERT), (-2.3, 3.3, -1, B600)):
        with L.dans(x, .3, z, FACE):
            L.c(0, 0, 0, .9, .12, C100, .02); L.c(0, .1, 0, .12, .7, B950, 0)
            with L.dans(0, 1.55, 0, (0, 0, 0 if s > 0 else PI)): L.poly([(-.22, -.7), (.22, -.7), (.22, .05), (.58, .05), (0, .75), (-.58, .05), (-.22, .05)], .2, pos(0, 0, -.1), k, .03)
    personne(L, 1.6, 4.0, ROUGE, a=-2.6, foulard=C100, bras=NUIT); personne(L, -1.7, 4.3, C300, a=2.4, foulard=B600); personne(L, 4.2, 1.5, B600, a=-1.4)
    for x, z, t in ((-4.2, -4.1, .9), (3.2, -4.0, .85), (4.3, -2.7, .75), (-4.2, -1.2, .8)): arbre(L, x, z, t, False)
    lampadaire(L, 1.5, -4.3); lampadaire(L, -4.3, 4.2)

# ---------- 9. Support : centre d'appel coiffé d'un casque ----------
def support(L):
    ilot(L); immeuble(L, -1.2, -1.2, 5.2, 2.9, 4.6, C50, 4, 4, 2, B800, C300)
    with L.dans(-1.2, 3.35, -1.2, FACE):
        L.c(0, 0, 0, 4, .16, B600, .04, seg=48)
        A = [(1.75 * math.cos(math.radians(t)), 2.0 + 1.85 * math.sin(math.radians(t)), 0) for t in range(-12, 193, 8)]
        L.tube(A, .2, B950, n=14); L.tube([(x * .93, 2 + (y - 2) * .93, 0) for x, y, z in A[6:-6]], .17, C300, n=12)
        for s in (-1, 1):
            with L.dans(s * 1.75, 1.4, 0, (0, 0, PI / 2)): L.c(0, -.35, 0, 1.6, .7, B800, .14, seg=40); L.c(0, -.12 + s * .46 - .13, 0, 1.3, .26, C300, .08, seg=40)
        L.tube([(1.85, .9, .15), (1.75, .5, .7), (1.3, .35, 1.25), (.75, .42, 1.5)], .08, B950, n=10); L.o(.6, .28, 1.5, .4, .34, .34, ROUGE)
        bulle(L, 0, 1.25, .1, 1.75, 1.15, BLANC, points=B800)
    # Entrée
    L.b(-1.2, .3, 1.2, 1.5, 1.7, .2, BLANC, .03); L.b(-1.2, .3, 1.26, 1.15, 1.5, .2, NUIT, .02); enseigne(L, 'SUPPORT', -1.2, 2.12, 1.3, 2.3)
    # Cabine téléphonique et bulles de discussion
    with L.dans(3.0, .3, -.4):
        L.b(0, 0, 0, 1.3, .14, 1.3, B950, .03); L.b(0, 2.35, 0, 1.4, .3, 1.4, ROUGE7, .06)
        for x in (-.55, .55):
            for z in (-.55, .55): L.b(x, .14, z, .12, 2.25, .12, B950, .01)
        L.b(0, .14, -.5, 1, 2.2, .06, C300, 0); L.b(0, 1.0, -.38, .4, .6, .2, NUIT, .03); L.b(-.5, .14, 0, .05, 2.2, 1, C300, 0); personne(L, .05, .1, ROUGE, a=PI, y=.14, foulard=C100)
    bulle(L, 2.3, 1.0, 2.5, 2.1, 1.2, B800, FACE, BLANC); bulle(L, 3.8, .75, 2.3, 1.25, .8, C300, FACE); L.c(2.3, .3, 2.5, .1, .8, B950, 0); L.c(3.8, .3, 2.3, .1, .6, B950, 0)
    personne(L, .5, 2.6, C300, a=-2.6, foulard=ROUGE, bras=NUIT); personne(L, 1.1, 3.8, B600, a=2.6); personne(L, -2.5, 2.4, B800, a=.4, foulard=C100); personne(L, -1.6, 3.2, C100, a=2.8, foulard=B600)
    for x, z, t in ((-4.3, 2.6, .8), (-4.2, 4.1, .9), (4.2, -4.1, .9), (2.6, -4.1, .8)): arbre(L, x, z, t)
    banc(L, -2.6, 4.2, PI); lampadaire(L, -.6, 4.3); lampadaire(L, 4.3, -2.2)

# ---------- 10. Profil et paramètres : carte d'identité géante, engrenages, réglages ----------
def profil(L):
    ilot(L)
    def engrenage(x, y, z, r, k, c, a=(0, 0, 0)):
        n = 10; P = []
        for i in range(n):
            for d, q in ((-.30, .8), (-.19, 1), (.19, 1), (.30, .8)): t = (i + d) / n * 2 * PI; P.append((q * r * math.cos(t), q * r * math.sin(t)))
        with L.dans(x, y, z, a): L.poly(P, .4, pos(0, 0, -.2), k, .05); L.tore(0, 0, .2, r * .5, r * .06, c); L.poly(rond(r * .3, 28), .05, pos(0, 0, .19), B950, 0)
    with L.dans(-1.2, .3, -1.2, FACE):
        socle_rond(L, 6.2)
        for x in (-1.6, 1.6): L.b(x, .3, 0, .3, .9, .3, B950, .04)
        L.poly(rect(5.4, 3.7, .34), .34, pos(0, 1.0, -.17), BLANC, .06); L.b(0, 3.95, .17, 5.0, .42, .05, B950, .02)
        L.poly(rect(1.75, 2.1, .02), .06, pos(-1.45, 1.4, .17), C100, .01); L.o(-1.45, 2.42, .16, .74, .8, .34, B800); L.poly([(.62 * math.cos(i / 16 * PI), .72 * math.sin(i / 16 * PI)) for i in range(17)], .12, pos(-1.45, 1.48, .22), B600, .03)
        for i, l in enumerate((2.3, 1.7, 2.0)): L.poly(capsule(l, .24), .06, pos(-.2 + l / 2, 3.2 - i * .5, .17), (B600, C300, C300)[i], .01)
        L.poly(rond(.3), .08, pos(1.95, 1.65, .17), VERT, .02); coche(L, 1.95, 1.66, .28, .3, BLANC)
    engrenage(2.9, 2.15, .1, 1.4, C300, BLANC, FACE); L.b(2.9, .3, .1, .3, .7, .3, B950, .03); engrenage(3.75, .95, 1.75, .62, B600, C100, FACE)
    # Tableau de réglages
    with L.dans(-.1, .3, 3.0, FACE):
        L.b(0, 0, 0, 2.7, .16, .8, C100, .03); L.poly(rect(2.5, 2.2, .02), .2, pos(0, .16, -.1), B950, .03)
        for i, on in enumerate((1, 0, 1)):
            y = 1.72 - i * .62; L.poly(capsule(1.0, .13), .04, pos(-.55, y + .12, .1), C300, 0); L.poly(capsule(.78, .38), .06, pos(.68, y, .1), VERT if on else B600, .02); L.poly(rond(.15, 20), .08, pos(.68 + (.19 if on else -.19), y + .19, .14), BLANC, .02)
    personne(L, 1.8, 2.8, ROUGE, a=-2.2, foulard=C100, bras=NUIT); personne(L, 1.6, 4.1, C300, a=-2.6, foulard=B600); personne(L, -2.6, 2.9, B600, a=1.4)
    for x, z, t in ((-4.2, 1.6, .8), (-4.1, 3.9, .9), (4.1, -4.0, .95), (2.4, -4.1, .8), (4.3, -2.2, .75)): arbre(L, x, z, t)
    banc(L, -2.4, 4.3, PI); lampadaire(L, -3.2, 2.2); lampadaire(L, 3.1, 4.3)

# ---------- 11. Notifications : la cloche sur son kiosque ----------
def notifications(L):
    ilot(L)
    with L.dans(-1.1, .3, -1.1, FACE):
        socle_rond(L, 6.2); L.c(0, .36, 0, 2.2, 1.9, B800, .05, seg=48)
        for i in range(10): a = i / 10 * 2 * PI; L.c(2.2 * math.cos(a), .36, 2.2 * math.sin(a), .22, 1.95, BLANC, 0)
        L.c(0, 2.3, 0, 5.2, .32, C300, .08, seg=64); L.c(0, 2.62, 0, 4.2, .14, BLANC, .04, seg=64)
        for s in (-1, 1): L.b(s * 2.0, 2.7, 0, .24, 3.9, .3, B950, .05)
        L.b(0, 6.5, 0, 4.5, .3, .4, B950, .08); L.tore(0, 6.35, 0, .28, .09, B950)
        L.o(0, 2.95, 0, .75, .7, .75, B950); tour(L, [(1.62, 0), (1.72, .1), (1.66, .28), (1.38, .55), (1.18, 1.05), (1.08, 1.7), (.86, 2.25), (.5, 2.6), (.12, 2.72)], 0, 3.35, 0, C300, 56); L.tore(0, 3.92, 0, 1.36, .06, B600, (PI / 2, 0, 0), 56)
        L.poly(rond(.62), .3, pos(1.3, 5.45, .85), ROUGE, .08); L.texte('1', .55, .06, 1.3, 5.2, 1.17, BLANC)
    # Cinq messages : commande, statut, livraison, paiement, live
    with L.dans(2.6, .3, 1.9, FACE):
        L.b(0, 0, 0, 3.0, .16, .8, C100, .03); L.poly(rect(2.8, 3.5, .02), .2, pos(0, .16, -.1), B950, .03)
        for i, k in enumerate((B600, C300, B800, VERT, ROUGE)):
            y = 2.98 - i * .65; L.b(0, y, .14, 2.5, .53, .1, BLANC, .02); L.poly(rond(.17, 20), .06, pos(-.95, y + .265, .19), k, .01); L.b(.1, y + .3, .2, 1.3, .09, .02, B800, 0); L.b(-.1, y + .13, .2, .9, .07, .02, C300, 0)
    # Boîte aux lettres
    with L.dans(-3.2, .3, 2.8, (0, .5, 0)): L.b(0, 0, 0, .14, .9, .14, B950, .02); L.b(0, .85, 0, .7, .62, 1.05, B600, .16, seg=3); L.b(0, 1.2, .53, .42, .06, .04, NUIT, 0); L.b(.4, 1.1, .1, .06, .5, .1, ROUGE, .01)
    personne(L, .7, 3.3, C300, a=.9, foulard=ROUGE, bras=NUIT); personne(L, 1.7, 3.9, B600, a=2.6, foulard=C100, bras=NUIT); personne(L, -1.9, 3.1, ROUGE, a=.3, bras=NUIT); personne(L, 3.9, 0, C100, a=-1.8, foulard=B600)
    for x, z, t in ((-4.2, .9, .8), (-4.2, 4.2, .85), (3.4, -4.0, .9), (4.3, -2.6, .75), (-4.1, -4.1, .9)): arbre(L, x, z, t)
    banc(L, -.8, 4.3, PI); lampadaire(L, -2.4, 4.2); lampadaire(L, 1.8, -4.3)

# ---------- Sol : 4 x 3 îlots ----------
def socle_rootmap(L):
    L.b(0, -1.7, 0, 51.4, 1, 39.4, C300, .3, seg=4); L.b(0, -.9, 0, 50.6, .7, 38.6, BLANC, .2, seg=4); L.b(0, -.2, 0, 49.4, .26, 37.4, ROUTE, .05)
    X, Z = (-12, 0, 12), (-6, 6)
    pas = lambda m: [-m + i * 1.6 for i in range(int(2 * m / 1.6) + 1)]
    for r in Z:
        for i in pas(23.6):
            if all(abs(i - c) > 2 for c in X): L.b(i, .05, r, .75, .02, .1, BLANC, 0)
    for r in X:
        for i in pas(17.6):
            if all(abs(i - c) > 2 for c in Z): L.b(r, .05, i, .1, .02, .75, BLANC, 0)
    for a in X:
        for d in Z:
            for s in (-1.5, 1.5):
                for k in range(6): q = -.78 + k * .31; L.b(a + s, .05, d + q, .55, .02, .17, BLANC, 0); L.b(a + q, .05, d + s, .17, .02, .55, BLANC, 0)
    for x, z, a, k in ((12.45, 10, -PI / 2, BLANC), (-17, 6.45, 0, B600), (19, 5.55, PI, C100), (-.45, -13, PI / 2, ROUGE), (.45, 14, -PI / 2, C100), (-18, -5.55, PI, BLANC), (17, -6.45, 0, B800), (-12.45, 13.5, PI / 2, B800), (6, -5.55, PI, C300)): voiture(L, x, z, a, k)

# On vend à gauche, on achète à droite, les services sont devant
MODULES = [('decouverte', decouverte, -6, -12), ('studio', studio, -18, 0), ('live', live, -18, -12), ('boutiques', boutique, -18, 12), ('commandes', commandes, 6, -12), ('panier', panier, 6, 0), ('wallet', wallet, 18, -12),
           ('livraison', lambda L: colis(L, 'DELIVERY', 3.1), 18, 0), ('support', support, 6, 12), ('profil', profil, 18, 12), ('notifications', notifications, -6, 12)]
def numerote(n, f):
    def g(L): f(L); totem(L, n)
    return g
LOTS = [('socle', socle_rootmap, 0, 0)] + [(nom, numerote(i + 1, f), x, z) for i, (nom, f, x, z) in enumerate(MODULES)] + [('centre', centre, -6, 0), ('moto', moto, 200, 0)]
