import os, sys
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from automate import AFD, AFN, AutomateError, charger

EX = os.path.join(os.path.dirname(__file__), "..", "exemples")


def test_afd_finit_par_01():
    a = charger(os.path.join(EX, "finit_par_01.json"))
    assert isinstance(a, AFD) and a.est_complet()
    for m in ["01", "1101", "001", "0101"]:
        assert a.accepte(m), m
    for m in ["", "0", "1", "10", "110", "012"]:
        assert not a.accepte(m), m


def test_afn_contient_ab():
    a = charger(os.path.join(EX, "contient_ab.json"))
    assert isinstance(a, AFN) and not a.est_deterministe()
    for m in ["ab", "bbab", "aabb", "abab"]:
        assert a.accepte(m), m
    for m in ["", "a", "ba", "bbb", "aaa"]:
        assert not a.accepte(m), m


def test_afn_epsilon():
    a = charger(os.path.join(EX, "epsilon_a_ou_b.json"))
    assert isinstance(a, AFN)
    assert a.accepte("a") and a.accepte("b")
    assert not a.accepte("") and not a.accepte("ab")


def test_afd_refuse_non_deterministe():
    with pytest.raises(AutomateError):
        AFD(etats={"q", "r"}, alphabet={"a"},
            transitions={("q", "a"): {"q", "r"}}, initial="q", finals={"r"})


def test_validation():
    with pytest.raises(AutomateError):
        AFN(etats={"q"}, alphabet={"a"}, transitions={("q", "b"): {"q"}},
            initial="q", finals=set())
    with pytest.raises(AutomateError):
        AFN(etats={"q"}, alphabet={"a"}, transitions={}, initial="z", finals=set())
