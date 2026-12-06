import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from automate import charger
from equivalence import equivalents, equivalents_par_minimisation
from minimisation import minimiser

EX = os.path.join(os.path.dirname(__file__), "..", "exemples")
c = lambda n: charger(os.path.join(EX, n + ".json"))


def test_afd_et_afn_equivalents():
    eq, contre = equivalents(c("finit_par_01"), c("finit_par_01_afn"))
    assert eq and contre is None
    assert equivalents_par_minimisation(c("finit_par_01"), c("finit_par_01_afn"))


def test_contre_exemple():
    a, b = c("finit_par_01"), c("contient_ab")
    eq, contre = equivalents(a, b)
    assert not eq
    assert a.accepte(contre) != b.accepte(contre)
    assert not equivalents_par_minimisation(a, b)


def test_automate_et_sa_minimisation():
    nm = c("non_minimal")
    assert equivalents(nm, minimiser(nm))[0]


def test_alphabets_differents():
    # meme langage "vide" restreint ? pair_de_a vs finit_par_01 : differents
    eq, contre = equivalents(c("nombre_pair_de_a"), c("finit_par_01"))
    assert not eq
    assert equivalents(c("nombre_pair_de_a"), c("nombre_pair_de_a"))[0]


def test_contre_exemple_mot_vide():
    # pair_de_a accepte le mot vide, finit_par_01 non
    eq, contre = equivalents(c("nombre_pair_de_a"), c("finit_par_01"))
    assert not eq and contre == ""
