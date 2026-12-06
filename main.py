"""Programme principal (terminal).

Usage :
  python main.py gui                  interface graphique
  python main.py                      menu interactif (texte)
  python main.py afficher F
  python main.py tester F mot [mot ...]       (mot vide : - ou eps)
  python main.py convertir F [-o sortie.json]  AFN -> AFD
  python main.py minimiser F [-o sortie.json]
  python main.py equivalence F1 F2
  python main.py dot F [-o sortie.dot]
  python main.py demo
  python main.py experiences
F = chemin d'un fichier JSON, ou nom d'un fichier du dossier exemples/.
"""
import argparse
import os
import sys

from affichage import description, vers_dot
from automate import AFD, charger, sauvegarder
from conversion import afn_vers_afd
from equivalence import equivalents, equivalents_par_minimisation
from minimisation import minimiser

DOSSIER = os.path.dirname(os.path.abspath(__file__))
EXEMPLES = os.path.join(DOSSIER, "exemples")


def trouver(chemin):
    for c in (chemin, chemin + ".json",
              os.path.join(EXEMPLES, chemin), os.path.join(EXEMPLES, chemin + ".json")):
        if os.path.isfile(c):
            return c
    raise SystemExit(f"Fichier introuvable : {chemin}")


def lire_mot(s):
    return "" if s in ("-", "eps") else s


def affiche_mot(m):
    return repr(m) if m else "epsilon (mot vide)"


# ---------- commandes ----------
def cmd_afficher(a):
    print(description(a))


def cmd_tester(a, mots):
    for m in mots:
        m = lire_mot(m)
        print(f"{affiche_mot(m):<22} -> {'ACCEPTE' if a.accepte(m) else 'REJETE'}")


def convertir(a):
    if isinstance(a, AFD):
        print("(deja deterministe : la construction est appliquee quand meme)")
    return afn_vers_afd(a)


def cmd_equivalence(a, b):
    eq, contre = equivalents(a, b)
    eq2 = equivalents_par_minimisation(a, b)
    print(f"Methode 1 (automate produit) : {'EQUIVALENTS' if eq else 'DIFFERENTS'}")
    if not eq:
        print(f"  contre-exemple le plus court : {affiche_mot(contre)}")
        print(f"  automate 1 : {'accepte' if a.accepte(contre) else 'rejette'} | "
              f"automate 2 : {'accepte' if b.accepte(contre) else 'rejette'}")
    print(f"Methode 2 (minimisation)     : {'EQUIVALENTS' if eq2 else 'DIFFERENTS'}")
    assert eq == eq2, "incoherence entre les deux methodes"


def sortie(automate, chemin):
    if chemin:
        sauvegarder(automate, chemin)
        print(f"-> sauvegarde dans {chemin}")


def titre(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)


def demo():
    titre("1. Un AFN : mots contenant 'ab'")
    afn = charger(trouver("contient_ab"))
    print(description(afn))
    cmd_tester(afn, ["ab", "bbab", "ba", "-"])
    titre("2. Conversion AFN -> AFD (sous-ensembles)")
    afd = afn_vers_afd(afn)
    print(description(afd))
    titre("3. Minimisation (AFD complet minimal)")
    print(description(minimiser(afd)))
    titre("4. Un AFD non minimal (5 etats, dont 1 inaccessible)")
    nm = charger(trouver("non_minimal"))
    print(description(nm))
    m = minimiser(nm)
    print(f"\nApres minimisation : {len(nm.etats)} -> {len(m.etats)} etats")
    print(description(m))
    titre("5. Equivalence")
    print("AFD 'finit par 01'  vs  AFN 'finit par 01' :")
    cmd_equivalence(charger(trouver("finit_par_01")), charger(trouver("finit_par_01_afn")))
    print("\nAFD 'finit par 01'  vs  AFN 'contient ab' :")
    cmd_equivalence(charger(trouver("finit_par_01")), afn)
    print("\nAFD non minimal  vs  sa version minimale :")
    cmd_equivalence(nm, m)


def interactif():
    courant, nom = None, None
    menu = """
--- MENU ---
1. Charger un automate        5. Minimiser (devient l'automate courant)
2. Afficher l'automate        6. Equivalence avec un autre automate
3. Tester des mots            7. Sauvegarder l'automate courant
4. Convertir AFN -> AFD       8. Lancer la demo
   (devient l'automate courant)  0. Quitter"""
    while True:
        print(menu)
        print(f"[courant : {nom or 'aucun'}]")
        try:
            choix = input("> ").strip()
            if choix == "0":
                return
            if choix == "8":
                demo()
            elif choix == "1":
                fichiers = sorted(f for f in os.listdir(EXEMPLES) if f.endswith(".json"))
                print("Exemples :", ", ".join(f[:-5] for f in fichiers))
                nom = input("Nom ou chemin : ").strip()
                courant = charger(trouver(nom))
                print(description(courant))
            elif courant is None:
                print("Charge d'abord un automate (choix 1).")
            elif choix == "2":
                print(description(courant))
            elif choix == "3":
                print("Entre des mots separes par des espaces (- = mot vide) :")
                cmd_tester(courant, input("> ").split())
            elif choix == "4":
                courant, nom = convertir(courant), nom + " (AFD)"
                print(description(courant))
            elif choix == "5":
                avant = len(courant.etats)
                courant, nom = minimiser(courant), nom + " (min)"
                print(f"{avant} -> {len(courant.etats)} etats")
                print(description(courant))
            elif choix == "6":
                autre = charger(trouver(input("Autre automate : ").strip()))
                cmd_equivalence(courant, autre)
            elif choix == "7":
                sortie(courant, input("Fichier de sortie (.json) : ").strip())
            else:
                print("Choix invalide.")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        except Exception as e:  # erreur de saisie ou d'automate : on continue
            print(f"Erreur : {e}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Environnement de manipulation des automates finis")
    sp = p.add_subparsers(dest="cmd")
    for nom_cmd in ("afficher", "convertir", "minimiser", "dot"):
        s = sp.add_parser(nom_cmd)
        s.add_argument("fichier")
        if nom_cmd != "afficher":
            s.add_argument("-o", "--sortie")
    s = sp.add_parser("tester")
    s.add_argument("fichier")
    s.add_argument("mots", nargs="+")
    s = sp.add_parser("equivalence")
    s.add_argument("fichier1")
    s.add_argument("fichier2")
    sp.add_parser("demo")
    sp.add_parser("experiences")
    sp.add_parser("interactif")
    sp.add_parser("gui")
    args = p.parse_args()

    if args.cmd in (None, "interactif"):
        interactif()
    elif args.cmd == "gui":
        try:
            import interface
        except ImportError:
            raise SystemExit("Tkinter n'est pas installe. Sur macOS avec Homebrew : "
                             "brew install python-tk")
        interface.lancer()
    elif args.cmd == "demo":
        demo()
    elif args.cmd == "experiences":
        import experiences
        experiences.lancer()
    elif args.cmd == "equivalence":
        cmd_equivalence(charger(trouver(args.fichier1)), charger(trouver(args.fichier2)))
    else:
        a = charger(trouver(args.fichier))
        if args.cmd == "afficher":
            cmd_afficher(a)
        elif args.cmd == "tester":
            cmd_tester(a, args.mots)
        elif args.cmd == "convertir":
            r = convertir(a)
            print(description(r))
            sortie(r, args.sortie)
        elif args.cmd == "minimiser":
            r = minimiser(a)
            print(f"{len(a.etats)} -> {len(r.etats)} etats")
            print(description(r))
            sortie(r, args.sortie)
        elif args.cmd == "dot":
            texte = vers_dot(a)
            if args.sortie:
                with open(args.sortie, "w", encoding="utf-8") as f:
                    f.write(texte)
                print(f"-> {args.sortie}")
            else:
                print(texte)


if __name__ == "__main__":
    main()