"""Affichage texte (terminal) et export DOT (Graphviz, optionnel)."""
from automate import AFD, EPSILON


def table_transitions(a):
    symboles = sorted(a.alphabet)
    if any(s == EPSILON for (_, s) in a.transitions):
        symboles.append(EPSILON)
    entetes = ["etat"] + [s if s else "eps" for s in symboles]
    lignes = []
    for q in sorted(a.etats):
        marque = ("->" if q == a.initial else "  ") + ("*" if q in a.finals else " ")
        cellules = [" ".join(sorted(a.transitions.get((q, s), ()))) or "-"
                    for s in symboles]
        lignes.append([marque + " " + q] + cellules)
    largeurs = [max(len(l[i]) for l in [entetes] + lignes) for i in range(len(entetes))]
    fmt = lambda l: " | ".join(c.ljust(w) for c, w in zip(l, largeurs))
    return "\n".join([fmt(entetes), "-+-".join("-" * w for w in largeurs)]
                     + [fmt(l) for l in lignes])


def description(a):
    genre = "AFD" if isinstance(a, AFD) or a.est_deterministe() else "AFN"
    details = []
    if genre == "AFD":
        details.append("complet" if a.est_complet() else "incomplet")
    if any(s == EPSILON for (_, s) in a.transitions):
        details.append("avec transitions epsilon")
    return (f"Type      : {genre}" + (f" ({', '.join(details)})" if details else "") + "\n"
            f"Etats Q   : {sorted(a.etats)}  ({len(a.etats)} etats)\n"
            f"Alphabet  : {sorted(a.alphabet)}\n"
            f"Initial   : {a.initial}\n"
            f"Finals F  : {sorted(a.finals)}\n"
            f"Transitions (->  = initial, * = final) :\n{table_transitions(a)}")


def vers_dot(a):
    """Texte DOT : `dot -Tpng fichier.dot -o fichier.png` pour obtenir une image."""
    lignes = ["digraph automate {", "  rankdir=LR;", '  __debut [shape=point];']
    for q in sorted(a.etats):
        forme = "doublecircle" if q in a.finals else "circle"
        lignes.append(f'  "{q}" [shape={forme}];')
    lignes.append(f'  __debut -> "{a.initial}";')
    aretes = {}
    for (q, s), cibles in a.transitions.items():
        for c in cibles:
            aretes.setdefault((q, c), []).append(s if s else "eps")
    for (q, c), labels in sorted(aretes.items()):
        lignes.append(f'  "{q}" -> "{c}" [label="{",".join(sorted(labels))}"];')
    lignes.append("}")
    return "\n".join(lignes)
