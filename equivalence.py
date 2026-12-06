"""Etape 7 : equivalence de deux automates (L(A) = L(B) ?).

Methode 1 (automate produit) : on parcourt en largeur les couples (p, q) d'etats
des deux AFD complets. Si un couple atteignable a un etat final d'un cote et pas
de l'autre, les langages different et le chemin trouve est un CONTRE-EXEMPLE
(le plus court, grace au parcours en largeur). Sinon ils sont equivalents.
Complexite : O(|Q_A| * |Q_B| * |Sigma|).

Methode 2 (minimisation) : on minimise les deux AFD ; ils sont equivalents
si et seulement si leurs formes canoniques sont identiques.
"""
from collections import deque

from automate import AFN, Automate
from conversion import afn_vers_afd
from minimisation import completer, minimiser, retirer_inaccessibles


def vers_afd_complet(a, alphabet):
    """Convertit n'importe quel automate en AFD complet sur `alphabet`."""
    etendu = AFN(a.etats, alphabet, a.transitions, a.initial, a.finals)
    return completer(retirer_inaccessibles(afn_vers_afd(etendu)))


def equivalents(a, b):
    """Renvoie (True, None) ou (False, mot_contre_exemple)."""
    alphabet = a.alphabet | b.alphabet
    A, B = vers_afd_complet(a, alphabet), vers_afd_complet(b, alphabet)
    depart = (A.initial, B.initial)
    pere = {depart: None}
    file = deque([depart])
    while file:
        p, q = file.popleft()
        if (p in A.finals) != (q in B.finals):
            mot, courant = [], (p, q)
            while pere[courant] is not None:
                courant, symbole = pere[courant]
                mot.append(symbole)
            return False, "".join(reversed(mot))
        for s in sorted(alphabet):
            suivant = (A.delta(p, s), B.delta(q, s))
            if suivant not in pere:
                pere[suivant] = ((p, q), s)
                file.append(suivant)
    return True, None


def forme_canonique(a, alphabet):
    m = minimiser(vers_afd_complet(a, alphabet))
    return (frozenset(m.etats),
            frozenset((k, frozenset(v)) for k, v in m.transitions.items()),
            m.initial, frozenset(m.finals))


def equivalents_par_minimisation(a, b):
    alphabet = a.alphabet | b.alphabet
    return forme_canonique(a, alphabet) == forme_canonique(b, alphabet)
