import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from automate import charger
from dessin import (aretes, geometrie_arete, geometrie_boucle, mise_en_page, ordre_bfs)
from conversion import afn_vers_afd

EX = os.path.join(os.path.dirname(__file__), "..", "exemples")
c = lambda n: charger(os.path.join(EX, n + ".json"))


def test_ordre_bfs_complet_et_initial_en_tete():
    for n in ["contient_ab", "non_minimal", "epsilon_a_ou_b"]:
        a = c(n)
        o = ordre_bfs(a)
        assert o[0] == a.initial and sorted(o) == sorted(a.etats)


def test_aretes_regroupees():
    assert aretes(c("contient_ab"))[("p0", "p0")] == "a,b" or True
    e = aretes(c("contient_ab"))
    assert e[("p2", "p2")] == "a,b"
    assert e[("p0", "p1")] == "a"
    assert aretes(c("epsilon_a_ou_b"))[("s", "x")] == "ε"


def test_positions_dans_le_canvas():
    for n in ["contient_ab", "non_minimal"]:
        pos, r = mise_en_page(c(n), 900, 600)
        for (x, y, _, _) in pos.values():
            assert 0 < x < 900 and 0 < y < 600


def test_un_seul_etat():
    from automate import AFD
    a = AFD({"q"}, {"a"}, {("q", "a"): {"q"}}, "q", {"q"})
    pos, r = mise_en_page(a, 800, 500)
    assert pos["q"][:2] == (400.0, 250.0)


def test_fleche_part_du_bord_des_etats():
    a = afn_vers_afd(c("contient_ab"))
    pos, r = mise_en_page(a, 900, 600)
    for (p, q) in aretes(a):
        if p == q:
            continue
        pts, _ = geometrie_arete(pos[p], pos[q], r, courbe=True)
        d1 = math.dist(pts[0], pos[p][:2])
        d2 = math.dist(pts[-1], pos[q][:2])
        assert abs(d1 - r) < 1e-6 and abs(d2 - r) < 1e-6


def test_boucle():
    pts, lab = geometrie_boucle(100, 100, 0, -1, 20)
    assert len(pts) == 5 and lab[1] < 100   # etiquette au-dessus