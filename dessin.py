"""Geometrie du dessin d'un automate (fonctions pures, sans Tkinter).

Les etats sont places sur un cercle (ordre = parcours en largeur depuis l'etat
initial). Les transitions sont des fleches droites, des courbes (quand la
transition inverse existe) ou des boucles (q -> q).
"""
import math
from collections import deque

from automate import EPSILON


def ordre_bfs(a):
    """Etats ordonnes par parcours en largeur depuis l'initial (puis les isoles)."""
    ordre, vus, file = [a.initial], {a.initial}, deque([a.initial])
    for_symboles = [EPSILON] + sorted(a.alphabet)
    while file:
        q = file.popleft()
        for s in for_symboles:
            for c in sorted(a.transitions.get((q, s), ())):
                if c not in vus:
                    vus.add(c)
                    ordre.append(c)
                    file.append(c)
    return ordre + sorted(a.etats - vus)


def aretes(a):
    """{(source, cible): 'a,b'} : transitions regroupees par couple d'etats."""
    d = {}
    for (q, s), cibles in a.transitions.items():
        for c in cibles:
            d.setdefault((q, c), []).append(s if s else "ε")
    return {k: ",".join(sorted(v)) for k, v in d.items()}


def rayon_noeud(a, largeur, hauteur):
    n = len(a.etats)
    r = min(40, max(18, 3.4 * max(len(q) for q in a.etats) + 8))
    if n > 14:
        R = max(40, min(largeur, hauteur) / 2 - 80)
        r = max(9, min(r, math.pi * R / n * 0.8))
    return r


def taille_police(r):
    return 11 if r >= 26 else 10 if r >= 18 else 8 if r >= 12 else 6


def mise_en_page(a, largeur, hauteur):
    """Renvoie ({etat: (x, y, ux, uy)}, rayon). (ux, uy) = direction vers l'exterieur."""
    r = rayon_noeud(a, largeur, hauteur)
    ordre = ordre_bfs(a)
    n = len(ordre)
    cx, cy = largeur / 2, hauteur / 2
    R = 0 if n == 1 else max(30, min(largeur, hauteur) / 2 - r - 55)
    pos = {}
    for i, q in enumerate(ordre):
        ang = math.pi + 2 * math.pi * i / n          # l'initial est a gauche
        ux, uy = (0.0, -1.0) if n == 1 else (math.cos(ang), math.sin(ang))
        pos[q] = (cx + R * ux, cy + R * uy, ux, uy)
    return pos, r


def _polaire(x, y, rayon, angle):
    return (x + rayon * math.cos(angle), y + rayon * math.sin(angle))


def geometrie_boucle(x, y, ux, uy, r):
    """Boucle q -> q : (points, position_etiquette)."""
    phi = math.atan2(uy, ux)
    pts = [_polaire(x, y, r, phi - 0.55), _polaire(x, y, r + 20, phi - 0.3),
           _polaire(x, y, r + 30, phi), _polaire(x, y, r + 20, phi + 0.3),
           _polaire(x, y, r, phi + 0.55)]
    return pts, _polaire(x, y, r + 42, phi)


def geometrie_arete(p, q, r, courbe):
    """Fleche de p vers q (p, q = (x, y, ux, uy)) : (points, position_etiquette)."""
    x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    decal = 28 if courbe else 0
    mx, my = (x1 + x2) / 2 + nx * decal, (y1 + y2) / 2 + ny * decal

    def bord(cx, cy):
        d = math.hypot(mx - cx, my - cy) or 1.0
        return (cx + (mx - cx) / d * r, cy + (my - cy) / d * r)

    s, e = bord(x1, y1), bord(x2, y2)
    pts = [s, (mx, my), e] if courbe else [s, e]
    # point milieu de la courbe, decale pour ne pas recouvrir le trait
    lx = 0.25 * s[0] + 0.5 * mx + 0.25 * e[0] + nx * 11
    ly = 0.25 * s[1] + 0.5 * my + 0.25 * e[1] + ny * 11
    return pts, (lx, ly)


def geometrie_initial(x, y, ux, uy, r):
    """Petite fleche entrante qui marque l'etat initial."""
    phi = math.atan2(uy, ux) + 1.25
    return [_polaire(x, y, r + 34, phi), _polaire(x, y, r + 1, phi)]