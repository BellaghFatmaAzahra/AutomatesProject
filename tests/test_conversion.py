import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from automate import AFD, charger
from conversion import afn_vers_afd
from experiences import afn_nieme_depuis_la_fin
from outils import meme_langage

EX = os.path.join(os.path.dirname(__file__), "..", "exemples")


def test_conversion_contient_ab():
    afn = charger(os.path.join(EX, "contient_ab.json"))
    afd = afn_vers_afd(afn)
    assert isinstance(afd, AFD)
    assert meme_langage(afn, afd, 9)


def test_conversion_epsilon():
    afn = charger(os.path.join(EX, "epsilon_a_ou_b.json"))
    afd = afn_vers_afd(afn)
    assert afd.accepte("a") and afd.accepte("b") and not afd.accepte("")
    assert meme_langage(afn, afd, 6)


def test_conversion_finit_par_01_afn():
    afn = charger(os.path.join(EX, "finit_par_01_afn.json"))
    assert meme_langage(afn, afn_vers_afd(afn), 10)


def test_explosion_exponentielle():
    for n in range(1, 8):
        afn = afn_nieme_depuis_la_fin(n)
        afd = afn_vers_afd(afn)
        assert len(afd.etats) == 2 ** n      # tous les sous-ensembles utiles
        assert meme_langage(afn, afd, min(9, n + 3))
