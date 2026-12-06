# Environnement de manipulation des automates finis (Projet 1)

Python 3.8+ ; aucune dependance (pytest uniquement pour les tests).
Les symboles de l'alphabet sont des caracteres uniques ; epsilon = chaine vide.

## Lancer
    python main.py                    # menu interactif
    python main.py demo               # demonstration complete
    python main.py afficher contient_ab
    python main.py tester contient_ab ab ba -     # "-" = mot vide
    python main.py convertir contient_ab -o afd.json
    python main.py minimiser non_minimal
    python main.py equivalence finit_par_01 finit_par_01_afn
    python main.py dot contient_ab -o a.dot       # puis: dot -Tpng a.dot -o a.png
    python main.py experiences        # tableaux de resultats experimentaux
    python -m pytest                  # tests automatiques

## Fichiers
| Fichier | Role (travail demande) |
|---|---|
| automate.py | 1-3 et 6 : definition formelle, AFD, AFN, appartenance, JSON |
| conversion.py | 4 : construction des sous-ensembles |
| minimisation.py | 5 : Moore + forme canonique |
| equivalence.py | 7 : automate produit (+ contre-exemple) et forme canonique |
| affichage.py | tables texte, export DOT |
| experiences.py | resultats experimentaux |
| exemples/ | automates d'exemple (JSON) |
| tests/ | tests pytest |

## Format JSON
    {"etats": [...], "alphabet": [...],
     "transitions": [[etat, symbole, [etats_cibles]], ...],   // symbole "" = epsilon
     "initial": "q0", "finals": [...]}


cd ProjetAutomates
source env/bin/activate