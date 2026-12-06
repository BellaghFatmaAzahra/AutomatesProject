"""Outils de verification par force brute (utilises par les tests et les experiences)."""
from itertools import product


def tous_les_mots(alphabet, longueur_max):
    """Genere tous les mots de longueur 0..longueur_max sur l'alphabet."""
    for n in range(longueur_max + 1):
        for t in product(sorted(alphabet), repeat=n):
            yield "".join(t)


def meme_langage(a, b, longueur_max=8):
    """Compare a et b sur tous les mots jusqu'a longueur_max (verification empirique)."""
    alphabet = a.alphabet | b.alphabet
    return all(a.accepte(m) == b.accepte(m)
               for m in tous_les_mots(alphabet, longueur_max))
