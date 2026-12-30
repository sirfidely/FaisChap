"""
FaisChap City : modélise la ville, calcule la lumière (Cycles) et l'exporte.

    blender -b --factory-startup -P blender/ville.py -- [--taille 1536] [--rayons 24] [--seulement live,colis] [--carte rootmap] [--apercu image.png]

Repère : celui de Three.js (x à droite, y en haut, z vers nous), converti à la fin.
Chaque quartier devient un seul objet : couleurs par sommet + une texture de lumière.
"""
import bpy, bmesh, math, random, sys, os, time
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda n, d: args[args.index(n) + 1] if n in args else d
TAILLE, RAYONS = int(opt('--taille', 1536)), int(opt('--rayons', 24))
SEULEMENT = [s for s in opt('--seulement', '').split(',') if s]
CARTE, APERCU = opt('--carte', 'ville'), opt('--apercu', '')
SORTIE = opt('--sortie', os.path.join(ICI, 'sortie' if CARTE == 'ville' else 'sortie-' + CARTE))
os.makedirs(SORTIE, exist_ok=True)

ROUGE, B950, B800, B600, NUIT = '#E0101F', '#3A0610', '#5A1420', '#7A3A42', '#1A0307'
C50, C100, C300, BLANC = '#FFF1EF', '#FFE1DD', '#E8A9A6', '#FFFFFF'
ROSE, ROUTE, FEUILLE, FEUILLE2, CIME = '#FBD0CB', '#F5CBC6', '#E8A9A6', '#F2BDB9', '#96565D'
PEAUX = ['#5A2E22', '#7A4A36', '#3F2018']
PI = math.pi

def lin(h):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1,)

VERS_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
DEBOUT = Matrix.Rotation(-PI / 2, 4, 'X')  # axe z des primitives Blender -> y

def rot(r):
    return Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')


class Lot:
    """Accumule les formes d'un quartier. (x, y, z) = centre de la base de la forme."""
    def __init__(s, nom, cx=0, cz=0):
        s.nom, s.centre, s.v, s.f, s.k, s.pile = nom, (cx, cz), [], [], [], [Matrix()]

    def dans(s, x=0, y=0, z=0, r=(0, 0, 0), e=1):
        s.pile.append(s.pile[-1] @ Matrix.Translation((x, y, z)) @ rot(r) @ Matrix.Scale(e, 4)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.pile.pop()

    def ajoute(s, bm, M, coul):
        M = s.pile[-1] @ M; n = len(s.v); bm.normal_update(); bm.verts.index_update()
        pts = [M @ v.co for v in bm.verts]; s.v += pts; c = lin(coul)
        for f in bm.faces:
            q = [pts[v.index] for v in f.verts]
            # Les dessous posés au sol ne se voient jamais
            if max(p.y for p in q) < .34 and (M.to_3x3() @ f.normal).normalized().y < -.9: continue
            s.f.append([n + v.index for v in f.verts]); s.k.append(c)
        bm.free()

    def b(s, x, y, z, l, h, p, coul, r=.05, a=(0, 0, 0), seg=2):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(l, h, p), verts=bm.verts)
        r = min(r, l * .45, h * .45, p * .45)
        if r > .012: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg if r > .03 else 1, profile=.5, affect='EDGES')
        s.ajoute(bm, Matrix.Translation((x, y + h / 2, z)) @ rot(a), coul)

    def c(s, x, y, z, d, h, coul, r=.04, a=(0, 0, 0), d2=None, seg=32):
        bm = bmesh.new(); seg = seg if d > .5 else 12
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=d / 2, radius2=(d if d2 is None else d2) / 2, depth=h)
        r = min(r, d * .3, h * .4)
        if r > .015 and d2 is None:
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5], offset=r, segments=2, profile=.5, affect='EDGES')
        s.ajoute(bm, Matrix.Translation((x, y + h / 2, z)) @ rot(a) @ DEBOUT, coul)

    def o(s, x, y, z, l, h, p, coul, sub=2):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=.5)
        s.ajoute(bm, Matrix.Translation((x, y + h / 2, z)) @ Matrix.Diagonal((l, h, p, 1)), coul)

    def poly(s, pts, ep, M, coul, r=.05):
        """Contour (x, y) extrudé en z sur ep"""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts]); f.normal_update()
        if f.normal.z > 0: f.normal_flip()
        g = bmesh.ops.extrude_face_region(bm, geom=[f])['geom']
        bmesh.ops.translate(bm, vec=(0, 0, ep), verts=[e for e in g if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if r > .012: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.z - ep) < 1e-5 for v in e.verts)], offset=r, segments=2, profile=.5, affect='EDGES')
        s.ajoute(bm, M, coul)

    def tube(s, pts, ray, coul, plat=1, n=20, bouts=True):
        """Trait épais à bouts ronds, dans le plan xy, comme le monogramme"""
        bm = bmesh.new(); P = [Vector((x, y, z)) for x, y, z in pts]; anneaux = []
        def anneau(c, t, k):
            nn = Vector((-t.y, t.x, 0)).normalized() if abs(t.x) + abs(t.y) > 1e-6 else Vector((1, 0, 0)); bb = t.cross(nn)
            anneaux.append([bm.verts.new(c + (nn * math.cos(i / n * 2 * PI) + bb * math.sin(i / n * 2 * PI) * plat) * ray * k) for i in range(n)])
        T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
        if bouts:
            for j in range(1, 6): a = j / 6 * PI / 2; anneau(P[0] - T[0] * ray * math.cos(a), T[0], math.sin(a))
        for p, t in zip(P, T): anneau(p, t, 1)
        if bouts:
            for j in range(5, 0, -1): a = j / 6 * PI / 2; anneau(P[-1] + T[-1] * ray * math.cos(a), T[-1], math.sin(a))
        for A, B in zip(anneaux, anneaux[1:]):
            for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bm.faces.new(anneaux[0][::-1]); bm.faces.new(anneaux[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        s.ajoute(bm, Matrix(), coul)

    def tore(s, x, y, z, R, r, coul, a=(0, 0, 0), n=40):
        bm = bmesh.new(); V = [[bm.verts.new(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v))) for v in [j / 10 * 2 * PI for j in range(10)]] for u in [i / n * 2 * PI for i in range(n)]]
        for i in range(n):
            for j in range(10): bm.faces.new((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][(j + 1) % 10], V[i][(j + 1) % 10]))
        s.ajoute(bm, Matrix.Translation((x, y, z)) @ rot(a), coul)

    def texte(s, t, h, ep, x, y, z, coul, a=(0, 0, 0)):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = h * 1.4; cu.extrude = ep / 2; cu.align_x = 'CENTER'; cu.resolution_u = 4
        cu.font = bpy.data.fonts.load(os.path.join(ICI, 'Outfit-Bold.ttf'), check_existing=True)
        ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        s.ajoute(bm, Matrix.Translation((x, y, z)) @ rot(a), coul)

    def objet(s):
        me = bpy.data.meshes.new(s.nom); me.from_pydata([VERS_BLENDER @ v for v in s.v], [], s.f); me.update()
        k = me.color_attributes.new('Couleur', 'FLOAT_COLOR', 'CORNER'); buf = []
        for f, c in zip(s.f, s.k): buf += c * len(f)
        k.data.foreach_set('color', buf)
        me.color_attributes.active_color = k
        ob = bpy.data.objects.new(s.nom, me); ob.location = (s.centre[0], -s.centre[1], 0); bpy.context.collection.objects.link(ob)
        return ob


# ---------- Contours ----------
def arrondi(pts, r, n=5):
    out = []
    for i, p in enumerate(pts):
        p = Vector(p); a = (Vector(pts[i - 1]) - p).normalized(); b = (Vector(pts[(i + 1) % len(pts)]) - p).normalized()
        demi = a.angle(b) / 2; d = r / math.tan(demi); c = p + (a + b).normalized() * (r / math.sin(demi))
        A, B = p + a * d - c, p + b * d - c; ang = math.atan2(A.x * B.y - A.y * B.x, A.dot(B)); t0 = math.atan2(A.y, A.x)
        out += [(c.x + r * math.cos(t0 + ang * k / n), c.y + r * math.sin(t0 + ang * k / n)) for k in range(n + 1)]
    return out
rect = lambda l, h, r: arrondi([(-l / 2, 0), (l / 2, 0), (l / 2, h), (-l / 2, h)], r)
capsule = lambda l, h: arrondi([(-l / 2, 0), (l / 2, 0), (l / 2, h), (-l / 2, h)], h * .499, 8)
triangle = lambda t: arrondi([(-t * .43, 0), (t * .43, t / 2), (-t * .43, t)], t * .09)
def pos(x, y, z, a=(0, 0, 0)): return Matrix.Translation((x, y, z)) @ rot(a)
VERS_X = (0, PI / 2, 0)

# ---------- Mobilier ----------
def lecture(L, x, y, z, t, coul, ep=.15, a=(0, 0, 0)): L.poly(triangle(t), ep, pos(x, y, z, a), coul, .03)

def arbre(L, x, z, t=1, rond=True):
    y = .3; L.c(x, y, z, .16 * t, .9 * t, B600, a=(0, 0, 0))
    if rond:
        for dx, dy, dz, d, k in ((0, .65, 0, 1.25, FEUILLE), (.32, 1.15, .12, .85, FEUILLE2), (-.3, 1.05, -.18, .8, FEUILLE), (.02, 1.5, -.02, .7, FEUILLE2)):
            L.o(x + dx * t, y + dy * t, z + dz * t, d * t, d * t, d * t, k)
    else:
        for k, (dy, d, h, col) in enumerate(((.5, 1.25, 1.1, B600), (1.05, 1.0, 1.0, '#88484F'), (1.6, .72, .95, CIME))): L.c(x, y + dy * t, z, d * t, h * t, col, d2=.05, seg=14)

def lampadaire(L, x, z):
    L.c(x, .3, z, .3, .12, B950); L.c(x, .3, z, .09, 1.9, B950, 0); L.o(x, 2.1, z, .36, .36, .36, BLANC)

def banc(L, x, z, a=0):
    with L.dans(x, .3, z, (0, a, 0)):
        for i in (-.14, 0, .14): L.b(0, .24, i, 1.3, .07, .11, B600, .02)
        for i in (-.5, .5): L.b(i, 0, 0, .1, .24, .36, B950, .02)
        L.b(0, .42, -.22, 1.3, .22, .06, B600, .02)

def personne(L, x, z, haut=C300, bas=B950, a=0, foulard=None, y=.3, bras=None, e=1):
    peau = PEAUX[int(abs(x * 7 + z * 13)) % 3]
    with L.dans(x, y, z, (0, a, 0), e):
        L.c(0, 0, 0, .34, .42, bas, .03, d2=.26); L.c(0, .38, 0, .36, .42, haut, .1); L.o(0, .8, 0, .3, .33, .3, peau)
        L.o(0, .94, -.03, .33, .24, .33, foulard or NUIT)
        if foulard: L.o(.1, 1.06, -.06, .17, .17, .17, foulard)
        for c in (-1, 1):
            leve = bras and c == 1; L.c(c * .22, .52 if leve else .42, .1 if leve else 0, .1, .34, peau, .03, a=(-1.1 if leve else 0, 0, c * .15))
        if bras: L.b(.22, .72, .3, .16, .22, .08, bras, .02)

def carton(L, x, y, z, t, a=0):
    with L.dans(x, y, z, (0, a, 0)):
        L.b(0, 0, 0, t, t * .8, t, C300, .03); L.b(0, .003, 0, t * .18, t * .8 + .012, t + .02, ROUGE, .0); L.b(t * .25, t * .3, t / 2, t * .28, t * .2, .02, BLANC, 0)

def voiture(L, x, z, a, coul):
    with L.dans(x, .06, z, (0, a, 0)):
        L.b(0, .14, 0, 1.9, .42, .9, coul, .13, seg=3); L.b(-.1, .5, 0, 1.1, .38, .8, NUIT, .14, seg=3); L.b(-.1, .8, 0, .85, .1, .7, coul, .04)
        for i in (-.58, .58):
            for j in (-.42, .42): L.c(i, .11, j, .36, .14, NUIT, .03, (PI / 2, 0, 0))
        for j in (-.28, .28): L.b(.94, .3, j, .04, .1, .18, BLANC, .01)

def facade(L, x, y, z, l, h, sens, nx, ny, vitre=B800, cadre=BLANC, fl=.5, fh=.68, saut=()):
    """Rangées de fenêtres encadrées sur une face : sens 0 = +z, 1 = +x, 2 = -z, 3 = -x"""
    with L.dans(x, y, z, (0, sens * PI / 2, 0)):
        for i in range(nx):
            for j in range(ny):
                if (i, j) in saut: continue
                X, Y = (i + .5) / nx * l - l / 2, (j + .5) / ny * h - fh / 2
                L.b(X, Y - .06, .02, fl + .14, fh + .12, .1, cadre, 0); L.b(X, Y, .03, fl, fh, .1, C100 if (i * 5 + j * 3 + sens) % 7 == 0 else vitre, 0)
                L.b(X, Y - .1, .08, fl + .24, .06, .16, cadre, .015)

def immeuble(L, x, z, l, h, p, mur, nx, nz, ny, vitre=B800, toit=BLANC, y=.3, bandeau=None):
    L.b(x, y, z, l, h, p, mur, .12, seg=3)
    L.b(x, y, z, l + .16, .3, p + .16, bandeau or toit, .05); L.b(x, y + h - .08, z, l + .3, .24, p + .3, toit, .07)
    L.b(x, y + h + .1, z, l - .1, .1, p - .1, C100, .02)
    for s, larg, n, d in ((0, l, nx, p / 2), (1, p, nz, l / 2), (2, l, nx, p / 2), (3, p, nz, l / 2)):
        dx, dz = ((0, d), (d, 0), (0, -d), (-d, 0))[s]
        facade(L, x + dx, y + .55, z + dz, larg - .3, h - .85, s, n, ny, vitre)

def auvent(L, x, y, z, l, k1, k2, prof=1.05, pente=.42):
    n = max(4, round(l / .34)); pas = l / n
    with L.dans(x, y, z, (pente, 0, 0)):
        for i in range(n):
            c = k1 if i % 2 else k2; X = -l / 2 + pas * (i + .5)
            L.b(X, 0, prof / 2, pas, .07, prof, c, 0)
            L.poly(arrondi([(-pas / 2, .06), (-pas / 2, -.2), (pas / 2, -.2), (pas / 2, .06)], pas * .3, 4), .05, pos(X, 0, prof - .03, (-pente, 0, 0)), c, 0)

def feuille_toit(L, x, y, z, larg, haut, long, coul, a=(0, 0, 0)):
    """Toit à deux pans, le long de l'axe z local"""
    L.poly([(-larg / 2, 0), (larg / 2, 0), (larg / 2, .12), (0, haut), (-larg / 2, .12)], long, pos(x, y, z, a) @ Matrix.Translation((0, 0, -long / 2)), coul, 0)

def ilot(L, sol=BLANC):
    L.b(0, 0, 0, 10, .24, 10, C300, .1); L.b(0, .04, 0, 9.8, .26, 9.8, sol, .06)

# ---------- Quartiers ----------
def compte(L):
    ilot(L)
    # Téléphone géant avec l'écran d'inscription
    with L.dans(-2.3, .3, .1, e=.84):
        L.c(0, 0, 0, 4.4, .25, C100, .06); L.c(0, .25, 0, 3.8, .2, BLANC, .06)
        L.poly(rect(3.3, 6.2, .5), .62, pos(0, .4, -.31), B950, .1); L.poly(rect(2.95, 5.8, .36), .05, pos(0, .6, .31), C50, .01)
        L.poly(capsule(.8, .16), .04, pos(0, 6.05, .35), B950, 0)
        L.poly([(.62 * math.cos(i / 32 * 2 * PI), .62 * math.sin(i / 32 * 2 * PI)) for i in range(32)], .1, pos(0, 4.95, .34), C300, .03)
        L.o(0, 5.0, .4, .42, .44, .2, B800); L.poly([(.42 * math.cos(i / 16 * PI), .36 * math.sin(i / 16 * PI)) for i in range(17)], .08, pos(0, 4.5, .42), B800, .03)
        for i, l in enumerate((2.3, 2.3)): L.poly(capsule(l, .46), .1, pos(0, 3.3 - i * .66, .34), BLANC, .03); L.poly(capsule(l * (.5 - i * .15), .1), .04, pos(-.35, 3.48 - i * .66, .43), C300, 0)
        for i in range(4): L.poly(rect(.42, .5, .08), .1, pos(-.84 + i * .56, 1.85, .34), C100, .03); L.o(-.84 + i * .56, 2.02, .42, .14, .14, .1, B950, 1)
        L.poly(capsule(2.3, .52), .16, pos(0, 1.0, .34), ROUGE, .05); lecture(L, 0, 1.12, .5, .28, BLANC, .05)
    # Maison du compte, à colonnes
    with L.dans(2.5, .3, -1.3):
        for i in range(3): L.b(0, i * .13, .2 - i * .12, 4.3 - i * .24, .14, 4.7 - i * .24, BLANC, .03)
        L.b(0, .39, -.35, 3.3, 2.05, 3, C50, .05)
        for x in (-1.5, -.5, .5, 1.5): L.c(x, .39, 1.75, .3, 1.95, BLANC, 0); L.b(x, .39, 1.75, .42, .12, .42, C100, .02); L.b(x, 2.26, 1.75, .42, .12, .42, C100, .02)
        for z in (-1.3, -.3, .7): L.c(1.8, .39, z, .3, 1.95, BLANC, 0); L.b(1.8, .39, z, .42, .12, .42, C100, .02)
        L.b(0, 2.38, .1, 4.1, .3, 4.1, C300, .05); L.poly([(-2.05, 0), (2.05, 0), (0, .95)], 4.1, pos(0, 2.68, -1.95), B600, .04); L.poly([(-1.6, 0), (1.6, 0), (0, .72)], .08, pos(0, 2.74, 2.13), C100, .02)
        L.o(0, 2.86, 2.2, .3, .3, .12, ROUGE)
        L.b(0, .39, 1.16, .9, 1.4, .08, B800, .03); L.o(.3, 1.0, 1.2, .09, .09, .09, C300, 1)
        for x in (-1.1, 1.1): L.b(x, 1.0, 1.15, .5, .8, .08, B800, .02)
    for x, z, t in ((-4.1, 3.9, .85), (-2.6, 4.2, .75), (-4.2, 2.2, .9), (4.1, -3.9, .95), (2.6, -4.1, .8), (.9, -4.2, .8)): arbre(L, x, z, t)
    banc(L, -2.2, 2.6); banc(L, -.9, 4.2); lampadaire(L, -3.4, 3); lampadaire(L, 3.9, 2.8)
    personne(L, -.8, 2.9, ROUGE, a=PI, bras=NUIT); personne(L, .7, 2.5, C300, foulard=B600, a=2.4); personne(L, 1.1, 4.4, B600, a=2.8, foulard=ROUGE)

def live(L):
    ilot(L)
    immeuble(L, -2.3, -2.3, 3.5, 8.4, 3.5, C300, 4, 4, 7, B950)
    immeuble(L, -2.3, -2.3, 2.4, 1.3, 2.4, C50, 3, 3, 1, B800, y=8.8)
    L.c(-2.3, 10.2, -2.3, .5, .3, B950); L.c(-2.3, 10.4, -2.3, .16, 2.4, B950, 0, d2=.08)
    for y, R in ((11, .75), (11.6, .5), (12.1, .28)): L.tore(-2.3, y, -2.3, R, .05, ROUGE, (PI / 2, 0, 0))
    L.o(-2.3, 12.6, -2.3, .42, .42, .42, ROUGE)
    with L.dans(-3.4, 8.8, -.95, (-.7, .5, 0)): L.c(0, 0, 0, .9, .28, BLANC, 0, d2=.2); L.c(0, -.2, 0, .1, .4, B950, 0)
    immeuble(L, 2.6, -2.7, 2.9, 4.8, 2.6, C50, 3, 3, 4, B600, C300)
    L.c(3.2, 5.3, -3.1, .9, .8, B600); L.c(3.2, 6.1, -3.1, 1, .25, B800, 0, d2=.1); L.b(2, 5.3, -2.3, .7, .35, .5, C100)
    # Scène et écran géant
    with L.dans(.9, .3, 1.35):
        L.b(0, 0, .1, 6.2, .4, 2.3, B950, .06); L.b(0, .4, .1, 5.9, .05, 2.1, B800, .02)
        for x in (-2.85, 2.85):
            for dx in (-.13, .13):
                for dz in (-.13, .13): L.c(x + dx, .4, -.5 + dz, .06, 4.9, B950, 0)
            for y in range(9): L.b(x, .7 + y * .52, -.5, .32, .05, .32, B950, 0)
        for dy in (0, .28): L.b(0, 5.0 + dy, -.36, 6, .07, .07, B950, 0); L.b(0, 5.0 + dy, -.64, 6, .07, .07, B950, 0)
        for x in (-2, -1, 0, 1, 2): L.c(x, 4.72, -.3, .28, .36, NUIT, .03, (-.5, 0, 0), d2=.2); L.o(x, 4.66, -.2, .2, .12, .2, C100, 1)
        L.poly(rect(5, 3.4, .16), .22, pos(0, 1.15, -.62), NUIT, .06); L.poly(rect(4.7, 3.1, .08), .04, pos(0, 1.3, -.4), B800, 0)
        L.poly([(1.25 * math.cos(i / 40 * 2 * PI), 1.25 * math.sin(i / 40 * 2 * PI)) for i in range(40)], .06, pos(0, 2.85, -.37), B600, .02)
        lecture(L, .1, 2.1, -.31, 1.5, ROUGE, .2)
        L.poly(capsule(1.25, .42), .1, pos(-1.6, 3.85, -.36), ROUGE, .03); lecture(L, -2.0, 3.96, -.26, .2, BLANC, .03); L.texte('LIVE', .2, .04, -1.45, 3.97, -.24, BLANC)
        personne(L, .9, .55, ROUGE, foulard=C300, y=.45, bras=C100, e=1.25)
        for x in (-2.3, 2.3): L.b(x, .45, .7, .5, .9, .45, NUIT, .05); L.poly([(.16 * math.cos(i / 16 * 2 * PI), .16 * math.sin(i / 16 * 2 * PI)) for i in range(16)], .03, pos(x, .75, .93), B600, 0); L.poly([(.1 * math.cos(i / 12 * 2 * PI), .1 * math.sin(i / 12 * 2 * PI)) for i in range(12)], .03, pos(x, 1.1, .93), B600, 0)
    k = [C300, B600, ROUGE, C100, B800]
    for i in range(7):
        for j in range(2): personne(L, -1.4 + i * .78 + j * .35, 3.5 + j * .75, k[(i * 2 + j) % 5], a=PI, foulard=[None, C300, None, ROUGE][(i + j) % 4], bras=NUIT if (i + j) % 3 == 0 else None)
    for x, z in ((-4.1, .6), (-4.2, 2.2), (4.3, -.6)): arbre(L, x, z, .8, False)
    lampadaire(L, -3.2, 4.3); banc(L, -3.3, 3.2, PI / 2)

def marche(L):
    ilot(L)
    with L.dans(-.2, .3, -2.4):
        L.b(0, 0, 0, 7.9, .14, 4.2, C100, .03)
        for x in (-3.6, -1.2, 1.2, 3.6):
            for z in (-1.8, 1.8): L.c(x, .14, z, .26, 2.6, B800, 0); L.b(x, .14, z, .42, .2, .42, B950, .03)
        L.b(0, 2.72, 0, 8.1, .2, 4.5, C300, .04)
        with L.dans(0, 2.92, 0, (0, PI / 2, 0)):
            feuille_toit(L, 0, 0, 0, 4.9, 1.75, 8.3, B600)
            for i in range(13):
                for c in (-1, 1): L.b(c * 1.22, .9, -4 + i * .667, 2.95, .07, .09, B800, 0, (0, 0, -c * .587))
            L.b(0, 1.7, 0, .3, .14, 8.4, B800, .04)
        L.poly(capsule(2.6, .62), .14, pos(0, 2.95, 2.4), ROUGE, .04); L.texte('MARCHÉ', .27, .05, 0, 3.12, 2.56, BLANC)
        for x in (-2.4, 0, 2.4):
            L.b(x, .14, .5, 1.7, .62, .9, BLANC, .05); L.b(x, .74, .5, 1.8, .07, 1, B600, .02)
            for i in range(4):
                for j in range(2): L.o(x - .6 + i * .4, .78, .3 + j * .4, .3, .3, .3, (ROUGE, C300, B600)[(i + j) % 3], 1)
            personne(L, x, -.35, C300, foulard=ROUGE if x else B600, y=.14)
        for x in (-3, -.9, 1.5): L.b(x, .14, -1.3, .8, .55, .6, C300, .03); L.b(x + .1, .69, -1.3, .6, .4, .5, B600, .03)
    for x, z, k in ((-3, 2.5, ROUGE), (0, 3.1, B600), (3, 2.5, ROUGE)):
        with L.dans(x, .3, z):
            L.b(0, 0, .1, 2, .7, .9, BLANC, .05); L.b(0, .68, .1, 2.1, .08, 1, C300, .02)
            for a in (-1, 1):
                for b in (-.4, .5): L.c(a * .98, 0, b, .08, 2 + (.2 if b < 0 else -.15), B950, 0)
            auvent(L, 0, 2.2, -.5, 2.3, BLANC, k)
            for i in range(3):
                X = -.62 + i * .62; L.c(X, .74, .15, .42, .16, C100, .02, d2=.5)
                for q in range(5): a = q / 5 * 2 * PI; L.o(X + .11 * math.cos(a), .84, .15 + .11 * math.sin(a), .17, .17, .17, (ROUGE, B600, C300)[i], 1)
            personne(L, .1, -.55, (C300, ROUGE, B600)[int(x / 3) + 1], foulard=(B600, C100, ROUGE)[int(x / 3) + 1], y=0)
    personne(L, -1.5, 4.1, B600, a=2.6, foulard=C300); personne(L, 1.6, 4.3, ROUGE, a=-2.7); personne(L, 4.2, 1.1, C300, a=-1, foulard=ROUGE)
    carton(L, -4.3, .3, 3.7, .6, .3); carton(L, 4.4, .3, 3.9, .55, -.2)
    arbre(L, -4.4, .6, .75); lampadaire(L, -1.5, 1.1); lampadaire(L, 1.5, 1.1)

def boutique(L):
    ilot(L)
    B = [(-3.55, 3.3, C300, B950, 1), (-1.18, 4.9, C50, ROUGE, 3), (1.18, 3.7, B600, B950, 2), (3.55, 5.9, C100, ROUGE, 4)]
    for n, (x, h, mur, k, ny) in enumerate(B):
        with L.dans(x, .3, -1.5):
            L.b(0, 0, 0, 2.3, h, 4.4, mur, .07); L.b(0, h - .05, 0, 2.38, .22, 4.55, BLANC, .06)
            L.b(0, 0, 2.2, 2.1, 1.75, .1, BLANC, .02); L.b(-.4, .28, 2.24, 1.1, 1.25, .08, NUIT, .02); L.b(.62, .04, 2.24, .62, 1.5, .08, B800, .02); L.o(.42, .75, 2.32, .08, .08, .08, C300, 1)
            for dx in (-.68, -.16): # mannequins en vitrine
                L.c(dx, .32, 2.32, .08, .3, C100, 0); L.c(dx, .55, 2.32, .34, .4, (ROUGE, C300)[int(dx < -.4) ^ (n & 1)], .02, d2=.16); L.o(dx, .98, 2.32, .15, .17, .12, C100, 1)
            auvent(L, 0, 2.15, 2.2, 2.2, BLANC, k)
            if h > 4.4:
                L.b(0, 2.62, 2.45, 1.9, .1, .6, BLANC, .02)
                for i in range(8): L.c(-.88 + i * .25, 2.72, 2.7, .05, .4, B950, 0)
                L.b(0, 3.12, 2.7, 1.9, .06, .07, B950, .01)
            eta = (h - 2.45) // 1.05
            for j in range(int(max(0, eta))):
                for dx in (-.5, .5): L.b(dx, 2.68 + j * 1.05, 2.2, .66, .84, .1, BLANC if mur != BLANC else C300, .02); L.b(dx, 2.74 + j * 1.05, 2.23, .5, .7, .09, B800 if mur != B600 else C100, 0)
            if n == 3: facade(L, 1.15, 1.2, 0, 4, 4.4, 1, 3, 4, B800)
            L.b(-.4, h + .15, -.9, .7, .45, .7, C100, .04)
    # Enseignes : sac et triangle
    with L.dans(-3.55, 3.75, .2):
        L.poly(arrondi([(-.62, 0), (.62, 0), (.5, 1), (-.5, 1)], .1), .3, pos(0, 0, 0), ROUGE, .05); L.tube([(.26 * math.cos(i / 10 * PI), 1 + .34 * math.sin(i / 10 * PI), .15) for i in range(11)], .06, B950, n=8); lecture(L, .03, .3, .3, .42, BLANC, .05)
    with L.dans(1.18, 4.2, .25): L.poly(capsule(1.9, .7), .22, pos(0, 0, 0), BLANC, .05); lecture(L, -.55, .18, .22, .34, ROUGE, .05); L.texte('MODE', .24, .05, .2, .22, .24, B950)
    for x in (-4, -1.2, 1.2, 4): L.b(x, .3, 2.1, .5, .35, .5, BLANC, .04); L.o(x, .55, 2.1, .62, .6, .62, FEUILLE)
    for x in (-2.8, 2.8): arbre(L, x, 4, .8)
    banc(L, 0, 3.9, PI) ; lampadaire(L, -1.4, 4.2); lampadaire(L, 1.4, 4.2)
    # Portant de vêtements sur le trottoir
    with L.dans(-.1, .3, 2.6):
        for x in (-.8, .8): L.c(x, 0, 0, .06, 1.15, B950, 0); L.b(x, 0, 0, .08, .05, .5, B950, 0)
        L.b(0, 1.12, 0, 1.7, .06, .06, B950, .01)
        for i in range(6): L.b(-.62 + i * .25, .38, 0, .09, .72, .4, (ROUGE, C300, B600, C100)[i % 4], .03)
    personne(L, -2.3, 2.7, C300, a=2.8, foulard=ROUGE); personne(L, 2.4, 2.6, B600, a=-2.6); personne(L, 1.3, 3.1, ROUGE, a=-2, foulard=C100); personne(L, -4.2, 3.6, C100, a=.6, foulard=B600)

def studio(L):
    ilot(L)
    with L.dans(-1.5, .3, -1.3):
        L.c(0, 0, 0, 6.2, .22, C100, .05, seg=64); L.c(0, .2, 0, 5.4, 3.3, C50, .1, seg=64); L.c(0, 1.25, 0, 5.52, 1.15, B800, .03, seg=64)
        for i in range(24): a = i / 24 * 2 * PI; L.b(2.74 * math.sin(a), 1.2, 2.74 * math.cos(a), .12, 1.25, .1, BLANC, .02, (0, a, 0))
        L.c(0, 3.4, 0, 5.9, .32, C300, .1, seg=64); L.c(0, 3.72, 0, 3.7, 1.3, BLANC, .1, seg=48); L.c(0, 4.05, 0, 3.8, .5, B600, .02, seg=48); L.c(0, 5.0, 0, 4, .26, C300, .08, seg=48)
        for i in range(20): a = i / 20 * 2 * PI; L.c(2.75 * math.sin(a), 3.7, 2.75 * math.cos(a), .06, .5, B950, 0)
        L.tore(0, 4.22, 0, 2.75, .04, B950, (PI / 2, 0, 0), 48)
        # Caméra géante sur le toit
        with L.dans(0, 5.25, 0, (0, PI / 4, 0)):
            L.c(0, 0, 0, .7, .35, B950); L.b(0, .3, 0, 2.3, 1.45, 1.1, ROUGE, .16, seg=3); L.poly(arrondi([(1.2, .75), (2.05, .4), (2.05, 1.65), (1.2, 1.3)], .08), .8, pos(0, 0, -.4), B950, .05)
            lecture(L, .05, .62, .55, .8, BLANC, .08)
            for x in (-.55, .5): L.c(x, 1.62, 0, .95, .3, B950, .05, (PI / 2, 0, 0)); L.c(x, 1.62, 0, .35, .36, C300, .03, (PI / 2, 0, 0))
        L.b(1.92, .2, 1.92, 1.3, 1.9, .2, BLANC, .04, (0, PI / 4, 0)); L.b(1.97, .2, 1.97, .95, 1.65, .2, B950, .03, (0, PI / 4, 0))
        L.poly(capsule(1.35, .44), .12, pos(1.98, 2.35, 1.98, (0, PI / 4, 0)), ROUGE, .03); L.texte('STUDIO', .18, .05, 2.08, 2.48, 2.08, BLANC, (0, PI / 4, 0))
    # Plateau extérieur : fond courbe, lampe annulaire, vendeuse
    with L.dans(3, .3, 2.6, (0, .35, 0)):
        L.c(0, 0, 0, 3.4, .16, B950, .04, seg=48)
        prof = [(-1.1 + 1.0 * (1 - math.sin(t)), .16 + 1.0 * (1 - math.cos(t))) for t in [i / 8 * PI / 2 for i in range(9)]]
        L.b(0, .16, -1.05, 2.5, 2.5, .1, C300, .04); L.b(0, .16, -.35, 2.5, .05, 1.4, C300, .02)
        personne(L, 0, -.45, ROUGE, foulard=C100, y=.2, bras=C300, e=1.35)
        L.c(.95, .16, .75, .08, 1.35, NUIT, 0); L.tore(.95, 1.95, .75, .46, .07, BLANC, (0, .5, 0)); L.b(.95, 1.72, .75, .26, .46, .06, NUIT, .02, (0, .5, 0))
        for i in range(3): a = i / 3 * 2 * PI; L.b(.95 + .16 * math.cos(a), .14, .75 + .16 * math.sin(a), .4, .05, .05, NUIT, 0, (0, -a, 0))
        with L.dans(-1.2, .16, .5): L.c(0, 0, 0, .07, 1.7, NUIT, 0); L.b(0, 1.6, 0, .75, .75, .25, NUIT, .04, (-.2, .7, 0)); L.b(.08, 1.65, .1, .64, .64, .16, BLANC, .02, (-.2, .7, 0))
    personne(L, 1.1, 4.1, B600, a=2.3, bras=NUIT)
    for x, z in ((-4.2, 3.7), (-2.8, 4.2), (4.2, -3.9), (2.9, -4.1), (-4.3, 2.4)): arbre(L, x, z, .78, False)
    banc(L, -1.7, 3.5, PI); lampadaire(L, -.4, 4.2); lampadaire(L, 3.8, -1.8)
    for x, y, z in ((2.7, .3, -2.4), (3.3, .3, -2.1), (2.95, .8, -2.25)): L.b(x, y, z, .7, .48, .55, NUIT, .04); L.b(x, y + .2, z, .72, .06, .57, C300, 0)

def colis(L, nom='COLIS', large=2.4):
    ilot(L)
    with L.dans(-.4, .3, -2.1):
        L.b(0, 0, 0, 8, 2.9, 4.1, C100, .06); L.b(0, 0, 0, 8.12, .35, 4.22, B600, .04)
        for i in range(-13, 14): L.b(i * .3, .35, 2.04, .05, 2.5, .06, C50, 0)
        for i, x in enumerate((-2.67, 0, 2.67)):
            L.poly([(-1.33, 0), (1.33, 0), (1.33, .25), (.9, 1.5), (-1.33, .25)], 4.3, pos(x, 2.9, -2.15), B600, .03)
            for z in (-1.2, 0, 1.2): L.b(x + 1.14, 3.38, z, .06, .78, .85, C100, .01, (0, 0, .33))
            L.b(x, .25, 2.08, 1.95, 2.05, .1, BLANC, .03); L.b(x, .3, 2.12, 1.7, 1.85, .08, B800, .01)
            for j in range(6): L.b(x, .45 + j * .29, 2.15, 1.7, .05, .06, B600, 0)
            L.b(x, .0, 2.5, 2, .26, .8, C300, .03)
            for c in (-.85, .85): L.b(x + c, .05, 2.93, .14, .2, .1, NUIT, .02)
        L.poly(capsule(large, .6), .14, pos(0, 2.55, 2.14), ROUGE, .04); L.texte(nom, .27, .05, .2, 2.71, 2.3, BLANC); lecture(L, .42 - large / 2, 2.7, 2.28, .3, BLANC, .04)
    carton(L, -3.9, .3, 1.9, 1); carton(L, -2.8, .3, 1.8, .9, .1); carton(L, -3.4, 1.1, 1.85, .85, -.15); carton(L, -4, .3, 3, .75, .2); carton(L, -3.3, 1.78, 1.8, .5, .4)
    # Convoyeur
    with L.dans(-1.1, .3, 3.9):
        for x in (-1.3, 0, 1.3): L.b(x, 0, 0, .1, .5, .6, B950, .02)
        L.b(0, .5, 0, 3.2, .12, .75, NUIT, .05)
        for i in range(12): L.b(-1.45 + i * .264, .6, 0, .08, .05, .62, B600, 0)
        for x, t in ((-1, .5), (0, .42), (.95, .55)): carton(L, x, .66, 0, t, x * .2)
    # Camionnette
    with L.dans(2.1, .3, 2.6):
        L.b(-.3, .28, 0, 2.6, 1.75, 1.55, BLANC, .12, seg=3); L.b(1.5, .28, 0, 1.15, 1.2, 1.5, ROUGE, .16, seg=3); L.b(1.72, .92, 0, .78, .48, 1.36, NUIT, .1); L.b(.2, .2, 0, 3.7, .16, 1.5, B950, .04)
        L.b(-.3, .75, .77, 2.55, .22, .04, ROUGE, 0); lecture(L, -.3, .7, .78, .95, ROUGE, .05)
        for x in (-1, 1.35):
            for z in (-.72, .72): L.c(x, .16, z, .58, .24, NUIT, .05, (PI / 2, 0, 0)); L.c(x, .16, z * 1.05, .26, .24, C300, .02, (PI / 2, 0, 0))
        for z in (-.5, .5): L.o(2.05, .5, z, .12, .22, .22, C50, 1)
    personne(L, .2, 2.3, ROUGE, a=-1.2, bras=C300); personne(L, -2.2, 3.1, B600, a=-.6, bras=C300); personne(L, 3.9 if nom == 'COLIS' else 2.6, 4.2, C300, a=-2.2, foulard=ROUGE)
    arbre(L, 4.4, -.4, .75); arbre(L, 4.4, -3.9, .85, False); lampadaire(L, 4.4, 1)

def parc(L, graine, kiosque):
    R = random.Random(graine)
    L.b(0, 0, 0, 10, .24, 10, C300, .1); L.b(0, .04, 0, 9.8, .26, 9.8, ROSE, .06)
    chemin = [(-5 + i * .5, 1.5 * math.sin(i / 20 * 2 * PI)) for i in range(21)]
    haut = [(max(-4.85, min(4.85, x)), z + .55) for x, z in chemin]; bas = [(max(-4.85, min(4.85, x)), z - .55) for x, z in chemin]
    L.poly([(x, -z) for x, z in haut + bas[::-1]], .05, pos(0, .29, 0, (-PI / 2, 0, 0)), C50, 0)
    et = lambda r, e: [(r * math.cos(t) * (1 + e * math.cos(2 * t)), r * .72 * math.sin(t) * (1 + .12 * math.cos(3 * t))) for t in [i / 40 * 2 * PI for i in range(40)]]
    ex, ez = 2.3, -2.7
    L.poly(et(1.9, .1), .1, pos(ex, .28, ez, (-PI / 2, 0, 0)), BLANC, .04); L.poly(et(1.6, .1), .04, pos(ex, .36, ez, (-PI / 2, 0, 0)), '#EFB5B2', 0)
    for i in range(5): L.o(ex + R.uniform(-1.8, 1.8), .28, ez + R.choice((-1.35, 1.35)) + R.uniform(-.1, .1), .4, .26, .34, C100, 1)
    pris = [(ex, ez, 2.2)] + ([(-2.4, 2.9, 1.7)] if kiosque else [(-2.6, 3, .9)]); n = 0
    for _ in range(400):
        x, z = R.uniform(-4.5, 4.5), R.uniform(-4.5, 4.5); t = R.uniform(.7, 1.1)
        if abs(z - 1.5 * math.sin((x + 5) / 10 * 2 * PI)) < 1.5 or any(math.hypot(x - a, z - b) < d + .5 for a, b, d in pris): continue
        arbre(L, x, z, t, R.random() > .35); pris.append((x, z, .45)); n += 1
        if n == 15: break
    if kiosque:
        with L.dans(-2.4, .3, 2.9):
            L.c(0, 0, 0, 2.6, .16, BLANC, .04); L.c(0, .16, 0, 1.6, .9, C50, .04); L.c(0, 1.02, 0, 1.8, .1, B600, .03)
            for i in range(6): a = i / 6 * 2 * PI; L.c(1 * math.cos(a), .16, 1 * math.sin(a), .08, 1.9, B950, 0)
            for i in range(12): # toit en ombrelle rayée
                a, b = i / 12 * 2 * PI, (i + 1) / 12 * 2 * PI; bm = bmesh.new(); v = [bm.verts.new(p) for p in ((1.45 * math.cos(a), 0, 1.45 * math.sin(a)), (0, .8, 0), (1.45 * math.cos(b), 0, 1.45 * math.sin(b)))]; bm.faces.new(v); L.ajoute(bm, pos(0, 2.05, 0), (ROUGE, BLANC)[i % 2])
            L.o(0, 2.8, 0, .2, .2, .2, ROUGE, 1); personne(L, 0, 0, ROUGE, y=.3, foulard=C300)
    else:
        L.c(-2.6, .28, 3, 1.5, .1, BLANC, .03); L.b(-2.6, .38, 3, .3, .5, .3, B950, .03); L.tore(-2.6, 1.3, 3, .5, .11, ROUGE)
    for x, d in ((-3.1, -.95), (1.2, 1.0), (3.6, .95)):
        z = 1.5 * math.sin((x + 5) / 10 * 2 * PI) + d; banc(L, x, z, 0 if d < 0 else PI)
    for x in (-1.2, 2.6): lampadaire(L, x, 1.5 * math.sin((x + 5) / 10 * 2 * PI) + .85)
    for i, x in enumerate((-4, -.4, .3, 3)): personne(L, x, 1.5 * math.sin((x + 5) / 10 * 2 * PI) + (.2, -.2)[i % 2], (ROUGE, C300, B600, B800)[i], a=R.uniform(-2, 2), foulard=(None, ROUGE, None, C100)[i], y=.33)

def centre(L):
    ilot(L, C50); L.c(0, .06, 0, 9.2, .27, ROSE, .02, seg=64); L.c(0, .08, 0, 6.4, .29, BLANC, .03, seg=64)
    for i in range(24): a = i / 24 * 2 * PI; L.b(2.6 * math.cos(a), .35, 2.6 * math.sin(a), .9, .03, .08, C100, 0, (0, -a, 0))
    L.c(0, .3, 0, 4.4, .42, C300, .08, seg=64); L.c(0, .55, 0, 4, .19, '#EFB5B2', .01, seg=64); L.c(0, .5, 0, 2.6, .55, B950, .08, seg=64); L.c(0, 1.0, 0, 2.1, .3, B800, .06, seg=48)
    for i in range(10): a = i / 10 * 2 * PI; L.o(1.65 * math.cos(a), .7, 1.65 * math.sin(a), .16, .28, .16, BLANC, 1)
    # Monogramme : mesures relevées sur le logo (497 x 719 px), trait de 104 px
    e = 4.9 / 719
    with L.dans(0, 1.25, 0, (0, PI / 4, 0)):
        P = lambda x, y: ((x - 262) * e, (719 - y) * e, 0)
        arc = lambda cx, cy, r, a, b, n: [P(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
        L.tube([P(138, 667 - i * 47) for i in range(10)] + arc(277, 190, 139, 180, 270, 14) + [P(312, 51)], 52 * e, ROUGE, .85)
        L.tube([P(52 + i * 52, 320) for i in range(6)], 51.5 * e, ROUGE, .84)
        L.tube(arc(312, 494, 174, -40, -320, 44), 51 * e, ROUGE, .83)
        L.poly([(x * e, y * e) for x, y in arrondi([(12, 225 - 75), (141, 225), (12, 225 + 75)], 13)], .5, pos(0, 0, -.25), ROUGE, .06)
    for i in range(12):
        a = i / 12 * 2 * PI + .26; arbre(L, 4.0 * math.cos(a), 4.0 * math.sin(a), .62)
    for i in range(4): a = i / 4 * 2 * PI; banc(L, 3.1 * math.sin(a), 3.1 * math.cos(a), a)
    personne(L, 1.9, 2.4, ROUGE, a=-2.4, bras=NUIT); personne(L, 2.5, 2, C300, a=-2.2, foulard=B600); personne(L, -2.4, 1.9, B600, a=2.2, foulard=ROUGE)

def socle(L):
    L.b(0, -1.7, 0, 39.4, 1, 39.4, C300, .3, seg=4); L.b(0, -.9, 0, 38.6, .7, 38.6, BLANC, .2, seg=4); L.b(0, -.2, 0, 37.4, .26, 37.4, ROUTE, .05)
    for r in (-6, 6):
        i = -17.6
        while i <= 17.6:
            if abs(abs(i) - 6) > 2: L.b(i, .05, r, .75, .02, .1, BLANC, 0); L.b(r, .05, i, .1, .02, .75, BLANC, 0)
            i += 1.6
    for a in (-6, 6):
        for d in (-6, 6):
            for s in (-1.5, 1.5):
                for k in range(6): q = -.78 + k * .31; L.b(a + s, .05, d + q, .55, .02, .17, BLANC, 0); L.b(a + q, .05, d + s, .17, .02, .55, BLANC, 0)
    for x, z, a, k in ((6.45, 9.6, -PI / 2, BLANC), (-9.5, 6.45, 0, B600), (14, 5.55, PI, C100), (5.55, -13.5, PI / 2, ROUGE), (-6.45, 14.5, PI / 2, C100), (-13, -5.55, PI, BLANC), (12, -6.45, 0, B800)): voiture(L, x, z, a, k)

def moto(L):
    """Livreur : roule vers +x"""
    with L.dans(e=1.4):
        for x in (-.62, .62): L.tore(x, .27, 0, .2, .085, NUIT, n=24); L.c(x, .17, 0, .2, .12, C300, .02, (PI / 2, 0, 0))
        L.b(-.05, .3, 0, .95, .16, .34, B950, .05); L.b(-.42, .4, 0, .62, .26, .38, ROUGE, .1, seg=3); L.b(-.3, .64, 0, .62, .1, .32, NUIT, .04)
        L.b(.42, .36, 0, .14, .72, .4, ROUGE, .06, (0, 0, .28), 3); L.c(.56, .3, 0, .08, .55, B950, 0, (0, 0, .28)); L.b(.3, 1.02, 0, .07, .07, .72, NUIT, .02); L.o(.47, .88, 0, .18, .2, .24, C50, 1)
        L.b(.62, .47, 0, .5, .05, .2, ROUGE, .02)
        L.b(-.68, .72, 0, .58, .56, .62, ROUGE, .06, seg=3); L.b(-.68, 1.24, 0, .62, .08, .66, BLANC, .03); lecture(L, -.68, .82, .31, .36, BLANC, .03); lecture(L, -.68, .82, -.31, .36, BLANC, .03, (0, PI, 0))
        L.b(-.12, .7, 0, .34, .56, .42, B800, .11, (0, 0, -.12), 3)
        for z in (-.2, .2): L.b(.12, .56, z, .46, .16, .16, B950, .06); L.b(.3, .3, z, .16, .36, .15, B950, .05); L.b(.34, .28, z, .28, .1, .16, NUIT, .04); L.b(.1, .98, z * 1.2, .46, .12, .12, B800, .05, (0, 0, -.12))
        L.o(-.08, 1.26, 0, .42, .42, .42, BLANC); L.b(.09, 1.38, 0, .12, .14, .32, NUIT, .05)

# ---------- Construction ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
LOTS = [('socle', socle, 0, 0), ('compte', compte, 12, 12), ('live', live, -12, -12), ('marche', marche, 12, -12), ('boutique', boutique, -12, 12), ('studio', studio, -12, 0), ('colis', colis, 0, -12),
        ('parc1', lambda L: parc(L, 4, True), 12, 0), ('parc2', lambda L: parc(L, 11, False), 0, 12), ('centre', centre, 0, 0), ('moto', moto, 200, 0)]
if CARTE != 'ville':  # une autre carte remplace LOTS, avec les mêmes outils
    with open(os.path.join(ICI, CARTE + '.py'), encoding='utf-8') as fichier: exec(compile(fichier.read(), CARTE + '.py', 'exec'))
objets = []
for nom, f, x, z in LOTS:
    L = Lot(nom, x, z); f(L); objets.append(L.objet())
print('MODELES', round(time.time() - t0, 1), 's', {o.name: len(o.data.polygons) for o in objets}, flush=True)

# Matière unique : la couleur vient des sommets
mat = bpy.data.materials.new('FaisChap'); mat.use_nodes = True; N = mat.node_tree
bsdf = next(n for n in N.nodes if n.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Roughness'].default_value = .9
att = N.nodes.new('ShaderNodeVertexColor'); att.layer_name = 'Couleur'; N.links.new(att.outputs['Color'], bsdf.inputs['Base Color'])
im = N.nodes.new('ShaderNodeTexImage'); N.nodes.active = im
for o in objets: o.data.materials.append(mat)

# Lumière : soleil franc de gauche + ciel blush, pour des ombres teintées
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = RAYONS; sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.cycles.use_adaptive_sampling = False
w = bpy.data.worlds.new('Ciel'); sc.world = w; w.use_nodes = True
fond = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); fond.inputs[0].default_value = (1, .83, .80, 1); fond.inputs[1].default_value = .5
so = bpy.data.lights.new('Soleil', 'SUN'); so.energy = 2.35; so.angle = .09; so.color = (1, .975, .96)
ob = bpy.data.objects.new('Soleil', so); bpy.context.collection.objects.link(ob)
ob.rotation_euler = (VERS_BLENDER @ Vector((-11, 27, 19))).to_track_quat('Z', 'Y').to_euler()

if APERCU:  # image de contrôle, sans calcul des textures ; --seulement cadre un seul îlot
    N.nodes.remove(im); vises = [o for o in objets if o.name in SEULEMENT]
    c = bpy.data.cameras.new('vue'); c.type = 'ORTHO'; c.ortho_scale = 15 if vises else 76; oc = bpy.data.objects.new('vue', c); sc.collection.objects.link(oc); sc.camera = oc
    but = (vises[0].location if vises else Vector((0, 0, 0))) + Vector((0, 0, 2.5 if vises else 0)); d = Vector((1, -1, .97)).normalized(); c.clip_end = 900
    oc.location = but + d * 200; oc.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = (900, 800) if vises else (1700, 1100); sc.render.filepath = os.path.abspath(APERCU); sc.render.film_transparent = False
    if vises:
        for o in objets: o.hide_render = o not in vises
    bpy.ops.render.render(write_still=True); sys.exit()

def debruiter(entree, sortie, px):
    """Passe la lumière dans OpenImageDenoise : peu de rayons, mais une image propre"""
    s2 = bpy.data.scenes.new('Debruitage'); g = bpy.data.node_groups.new('Debruitage', 'CompositorNodeTree'); s2.compositing_node_group = g
    g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    a, d, z = g.nodes.new('CompositorNodeImage'), g.nodes.new('CompositorNodeDenoise'), g.nodes.new('NodeGroupOutput')
    a.image = entree; g.links.new(a.outputs[0], d.inputs[0]); g.links.new(d.outputs[0], z.inputs[0])
    R = s2.render; R.resolution_x = R.resolution_y = px; R.resolution_percentage = 100; R.use_compositing = True; R.filepath = sortie; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGB'
    s2.view_settings.view_transform = 'Standard'; s2.camera = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s2.collection.objects.link(s2.camera); R.engine = 'CYCLES'; s2.cycles.samples = 1
    bpy.ops.render.render(write_still=True, scene=s2.name); bpy.data.scenes.remove(s2); bpy.data.node_groups.remove(g)

def seul(o):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o

for o in objets:
    t = time.time(); seul(o)
    o.data.uv_layers.new(name='Lumiere')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0012, area_weight=0, correct_aspect=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    print('UV', o.name, round(time.time() - t, 1), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, 'faischap-city.blend' if CARTE == 'ville' else CARTE + '.blend'), compress=True)

for o in objets:
    if SEULEMENT and o.name not in SEULEMENT: continue
    t = time.time(); px = TAILLE // 4 if o.name == 'moto' else TAILLE
    img = bpy.data.images.new('L_' + o.name, px, px, float_buffer=True); im.image = img; seul(o)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=max(2, px // 512), margin_type='EXTEND', use_clear=True)
    chemin = os.path.join(SORTIE, o.name + '.png'); img.filepath_raw = chemin; img.file_format = 'PNG'; img.save()
    debruiter(img, chemin, px)
    print('LUMIERE', o.name, round(time.time() - t, 1), 's', flush=True)

# Export : une matière par nœud côté web, donc géométrie seule
for o in objets:
    if o.name == 'moto': o.location = (0, 0, 0)
    o.select_set(True)
im.image = None; N.nodes.remove(im)
bpy.ops.export_scene.gltf(filepath=os.path.join(SORTIE, 'ville.glb'), export_format='GLB', export_normals=False, export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
    export_cameras=False, export_lights=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_texcoord_quantization=13)
print('FINI', round(time.time() - t0), 's', os.path.getsize(os.path.join(SORTIE, 'ville.glb')) // 1024, 'Ko', flush=True)
