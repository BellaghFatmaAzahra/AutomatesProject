"""Resultats experimentaux : `python main.py experiences`.

Exp. 1 : explosion exponentielle de la construction des sous-ensembles.
   AFN a n+1 etats pour L_n = "le n-ieme symbole avant la fin est un 1".
   Le plus petit AFD complet en a 2^n.
Exp. 2 : minimisation d'AFD aleatoires (2 symboles, graine fixee).
"""
import random
import time

from automate import AFD, AFN
from conversion import afn_vers_afd
from minimisation import minimiser
from outils import meme_langage


def afn_nieme_depuis_la_fin(n):
    etats = {f"s{i}" for i in range(n + 1)}
    t = {("s0", "0"): {"s0"}, ("s0", "1"): {"s0", "s1"}}
    for i in range(1, n):
        t[(f"s{i}", "0")] = {f"s{i+1}"}
        t[(f"s{i}", "1")] = {f"s{i+1}"}
    return AFN(etats, {"0", "1"}, t, "s0", {f"s{n}"})


def afd_aleatoire(n, graine=0):
    rnd = random.Random(graine)
    etats = [f"r{i}" for i in range(n)]
    t = {(q, a): {rnd.choice(etats)} for q in etats for a in "ab"}
    finals = {q for q in etats if rnd.random() < 0.5}
    return AFD(set(etats), {"a", "b"}, t, "r0", finals)


def chrono(f, *args):
    debut = time.perf_counter()
    res = f(*args)
    return res, time.perf_counter() - debut


def experience_sous_ensembles(nmax=12):
    print("Experience 1 : AFN -> AFD (explosion exponentielle)")
    print(f"{'n':>3} | {'AFN':>4} | {'AFD':>6} | {'AFD min':>7} | {'t conv (s)':>10} | "
          f"{'t min (s)':>9} | langage verifie (mots <= 8)")
    print("-" * 80)
    for n in range(1, nmax + 1):
        afn = afn_nieme_depuis_la_fin(n)
        afd, t1 = chrono(afn_vers_afd, afn)
        mini, t2 = chrono(minimiser, afd)
        ok = meme_langage(afn, mini, 8) if n <= 6 else "(non teste)"
        print(f"{n:>3} | {len(afn.etats):>4} | {len(afd.etats):>6} | {len(mini.etats):>7} | "
              f"{t1:>10.4f} | {t2:>9.4f} | {ok}")


def experience_minimisation(tailles=(50, 200, 800, 3200)):
    print("\nExperience 2 : minimisation d'AFD aleatoires")
    print(f"{'|Q|':>5} | {'accessibles':>11} | {'AFD min':>7} | {'t min (s)':>9}")
    print("-" * 45)
    for n in tailles:
        afd = afd_aleatoire(n)
        mini, t = chrono(minimiser, afd)
        from minimisation import accessibles
        print(f"{n:>5} | {len(accessibles(afd)):>11} | {len(mini.etats):>7} | {t:>9.4f}")


def lancer():
    experience_sous_ensembles()
    experience_minimisation()
