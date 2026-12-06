"""Automates finis : definition formelle, AFD, AFN (avec transitions epsilon).

Un automate fini est un quintuplet A = (Q, Sigma, delta, q0, F) :
  Q      : ensemble fini d'etats
  Sigma  : alphabet fini
  delta  : fonction de transition
           AFD : Q x Sigma -> Q                (au plus un successeur)
           AFN : Q x (Sigma U {eps}) -> P(Q)   (ensemble de successeurs)
  q0     : etat initial (q0 dans Q)
  F      : ensemble des etats finals (F inclus dans Q)

Representation interne commune : transitions = {(etat, symbole): {etats}}
"""
import json
from dataclasses import dataclass

EPSILON = ""  # symbole de la transition vide


class AutomateError(ValueError):
    """Automate mal forme."""


@dataclass
class Automate:
    etats: set
    alphabet: set
    transitions: dict
    initial: str
    finals: set

    def __post_init__(self):
        self.etats = set(self.etats)
        self.alphabet = set(self.alphabet)
        self.finals = set(self.finals)
        # normalise : chaque valeur devient un ensemble d'etats
        self.transitions = {
            cle: ({v} if isinstance(v, str) else set(v))
            for cle, v in self.transitions.items()
        }
        self._valider()

    # ---------- validation ----------
    def _valider(self):
        if EPSILON in self.alphabet:
            raise AutomateError("epsilon ne peut pas etre dans l'alphabet")
        if self.initial not in self.etats:
            raise AutomateError(f"etat initial inconnu : {self.initial}")
        if not self.finals <= self.etats:
            raise AutomateError("etats finals hors de Q")
        for (q, a), cibles in self.transitions.items():
            if q not in self.etats:
                raise AutomateError(f"etat source inconnu : {q}")
            if a != EPSILON and a not in self.alphabet:
                raise AutomateError(f"symbole inconnu : {a!r}")
            if not cibles <= self.etats:
                raise AutomateError(f"etat cible inconnu depuis ({q}, {a!r})")

    # ---------- proprietes ----------
    def est_deterministe(self):
        """Pas de transition epsilon et au plus un successeur par (q, a)."""
        if any(a == EPSILON for (_, a) in self.transitions):
            return False
        return all(len(v) <= 1 for v in self.transitions.values())

    def est_complet(self):
        """Une transition pour chaque couple (q, a)."""
        return all(self.transitions.get((q, a))
                   for q in self.etats for a in self.alphabet)

    # ---------- semantique ----------
    def fermeture_epsilon(self, ensemble):
        """Etats atteignables depuis `ensemble` par des transitions epsilon."""
        resultat, pile = set(ensemble), list(ensemble)
        while pile:
            e = pile.pop()
            for s in self.transitions.get((e, EPSILON), set()):
                if s not in resultat:
                    resultat.add(s)
                    pile.append(s)
        return resultat

    def pas(self, ensemble, symbole):
        """Etats atteints depuis `ensemble` en lisant `symbole` (avec eps)."""
        suivants = set()
        for e in self.fermeture_epsilon(ensemble):
            suivants |= self.transitions.get((e, symbole), set())
        return self.fermeture_epsilon(suivants)

    def accepte(self, mot):
        """Le mot appartient-il au langage reconnu ? (marche pour AFD et AFN)"""
        courants = self.fermeture_epsilon({self.initial})
        for symbole in mot:
            if symbole not in self.alphabet:
                return False
            courants = self.pas(courants, symbole)
            if not courants:
                return False
        return bool(courants & self.finals)

    # ---------- entrees / sorties ----------
    def vers_dict(self):
        return {
            "etats": sorted(self.etats),
            "alphabet": sorted(self.alphabet),
            "transitions": [[q, a, sorted(c)] for (q, a), c
                            in sorted(self.transitions.items())],
            "initial": self.initial,
            "finals": sorted(self.finals),
        }


class AFN(Automate):
    """Automate non deterministe (plusieurs successeurs et epsilon permis)."""


class AFD(Automate):
    """Automate deterministe : refuse tout ce qui n'est pas deterministe."""

    def __post_init__(self):
        super().__post_init__()
        if not self.est_deterministe():
            raise AutomateError("un AFD ne peut pas avoir d'epsilon "
                                "ni plusieurs successeurs pour (q, a)")

    def delta(self, q, a):
        """Fonction de transition : etat suivant, ou None si absente."""
        cibles = self.transitions.get((q, a))
        return next(iter(cibles)) if cibles else None

    def accepte(self, mot):
        q = self.initial
        for symbole in mot:
            q = self.delta(q, symbole)
            if q is None:
                return False
        return q in self.finals


def depuis_dict(d):
    """Construit un AFD si l'automate est deterministe, sinon un AFN."""
    args = dict(
        etats=d["etats"], alphabet=d["alphabet"], initial=d["initial"],
        finals=d["finals"],
        transitions={(q, a): set(c) for q, a, c in d["transitions"]},
    )
    candidat = Automate(**args)
    return (AFD if candidat.est_deterministe() else AFN)(**args)


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return depuis_dict(json.load(f))


def sauvegarder(automate, chemin):
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(automate.vers_dict(), f, indent=2, ensure_ascii=False)
