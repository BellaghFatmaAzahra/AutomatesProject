import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from automate import charger
from conversion import afn_vers_afd
from experiences import afd_aleatoire, afn_nieme_depuis_la_fin
from minimisation import minimiser, retirer_inaccessibles
from outils import meme_langage

EX = os.path.join(os.path.dirname(__file__), "..", "exemples")


def test_non_minimal_passe_a_2_etats():
    nm = charger(os.path.join(EX, "non_minimal.json"))
    m = minimiser(nm)
    assert len(m.etats) == 2
    assert m.est_complet()
    assert meme_langage(nm, m, 10)
    assert m.accepte("ba") and not m.accepte("ab")   # mots finissant par a


def test_deja_minimal_reste_minimal():
    a = charger(os.path.join(EX, "nombre_pair_de_a.json"))
    m = minimiser(a)
    assert len(m.etats) == 2 and meme_langage(a, m, 10)


def test_idempotence():
    nm = charger(os.path.join(EX, "non_minimal.json"))
    m1 = minimiser(nm)
    m2 = minimiser(m1)
    assert m1.transitions == m2.transitions and m1.finals == m2.finals


def test_afd_aleatoires():
    for graine in range(10):
        a = afd_aleatoire(30, graine)
        m = minimiser(a)
        assert len(m.etats) <= len(retirer_inaccessibles(a).etats) + 1
        assert meme_langage(a, m, 8)


def test_taille_minimale_connue():
    for n in range(1, 7):
        afn = afn_nieme_depuis_la_fin(n)
        assert len(minimiser(afn_vers_afd(afn)).etats) == 2 ** n
