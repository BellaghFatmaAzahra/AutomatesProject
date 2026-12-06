"""Etape 4 : AFN -> AFD par la construction des sous-ensembles.

Idee : un etat de l'AFD est un ENSEMBLE d'etats de l'AFN (ceux dans lesquels
l'AFN peut se trouver apres avoir lu le meme prefixe).
  - etat initial   : fermeture-epsilon({q0})
  - transition     : delta_D(S, a) = fermeture-epsilon( U_{q in S} delta_N(q, a) )
  - etat final     : tout ensemble qui contient au moins un etat final de l'AFN
Seuls les sous-ensembles ACCESSIBLES sont construits (l'ensemble vide, qui serait
un etat puits, est omis : l'AFD obtenu est donc eventuellement incomplet).
Complexite : au pire 2^|Q| etats.
"""
from collections import deque

from automate import AFD


def nom_sous_ensemble(s):
    return "{" + ",".join(sorted(s)) + "}"


def afn_vers_afd(afn):
    ordre = sorted(afn.alphabet)
    depart = frozenset(afn.fermeture_epsilon({afn.initial}))
    vus = {depart}
    file = deque([depart])
    transitions = {}
    while file:
        S = file.popleft()
        for a in ordre:
            T = frozenset(afn.pas(S, a))
            if not T:
                continue
            transitions[(nom_sous_ensemble(S), a)] = {nom_sous_ensemble(T)}
            if T not in vus:
                vus.add(T)
                file.append(T)
    etats = {nom_sous_ensemble(S) for S in vus}
    finals = {nom_sous_ensemble(S) for S in vus if S & afn.finals}
    return AFD(etats, afn.alphabet, transitions, nom_sous_ensemble(depart), finals)
