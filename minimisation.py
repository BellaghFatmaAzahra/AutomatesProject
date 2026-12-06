"""Etape 5 : minimisation d'un AFD (algorithme de Moore).

Principe : on partitionne les etats en classes d'equivalence.
  1. Partition initiale : {finals, non-finals}.
  2. Deux etats restent dans la meme classe s'ils sont dans la meme classe
     ET si, pour chaque symbole, leurs successeurs sont dans la meme classe.
  3. On raffine jusqu'a stabilite ; chaque classe devient un etat.
Pre-traitement : retirer les etats inaccessibles, puis completer avec un puits.
Le resultat est l'AFD complet minimal, renomme m0, m1, ... dans l'ordre d'un
parcours en largeur : c'est une FORME CANONIQUE (deux langages egaux donnent
exactement le meme automate).
Complexite : O(|Q|^2 |Sigma|) au pire.
"""
from collections import deque

from automate import AFD
from conversion import afn_vers_afd


def completer(afd):
    """Ajoute un etat puits pour rendre l'AFD complet."""
    if afd.est_complet():
        return afd
    puits = "puits"
    while puits in afd.etats:
        puits += "_"
    transitions = {cle: set(v) for cle, v in afd.transitions.items()}
    for q in afd.etats | {puits}:
        for a in afd.alphabet:
            if not transitions.get((q, a)):
                transitions[(q, a)] = {puits}
    return AFD(afd.etats | {puits}, afd.alphabet, transitions, afd.initial, afd.finals)


def accessibles(afd):
    vus, file = {afd.initial}, deque([afd.initial])
    while file:
        q = file.popleft()
        for a in afd.alphabet:
            s = afd.delta(q, a)
            if s is not None and s not in vus:
                vus.add(s)
                file.append(s)
    return vus


def retirer_inaccessibles(afd):
    acc = accessibles(afd)
    transitions = {(q, a): c for (q, a), c in afd.transitions.items() if q in acc}
    return AFD(acc, afd.alphabet, transitions, afd.initial, afd.finals & acc)


def partition_moore(afd):
    """Renvoie {etat: numero_de_classe} pour un AFD complet."""
    ordre = sorted(afd.alphabet)
    classe = {q: int(q in afd.finals) for q in afd.etats}
    nb = len(set(classe.values()))
    while True:
        signature = {q: (classe[q], tuple(classe[afd.delta(q, a)] for a in ordre))
                     for q in afd.etats}
        numeros, nouvelle = {}, {}
        for q in sorted(afd.etats):
            nouvelle[q] = numeros.setdefault(signature[q], len(numeros))
        if len(numeros) == nb:
            return nouvelle
        classe, nb = nouvelle, len(numeros)


def minimiser(automate):
    """AFD (ou AFN, converti d'abord) -> AFD complet minimal, forme canonique."""
    afd = automate if isinstance(automate, AFD) else afn_vers_afd(automate)
    afd = completer(retirer_inaccessibles(afd))
    classe = partition_moore(afd)
    representant = {}
    for q in sorted(afd.etats):
        representant.setdefault(classe[q], q)

    # renommage canonique m0, m1, ... par parcours en largeur
    ordre = sorted(afd.alphabet)
    nom = {classe[afd.initial]: "m0"}
    file = deque([classe[afd.initial]])
    transitions = {}
    while file:
        c = file.popleft()
        for a in ordre:
            d = classe[afd.delta(representant[c], a)]
            if d not in nom:
                nom[d] = f"m{len(nom)}"
                file.append(d)
            transitions[(nom[c], a)] = {nom[d]}
    finals = {nom[c] for c in nom if representant[c] in afd.finals}
    return AFD(set(nom.values()), afd.alphabet, transitions, "m0", finals)
