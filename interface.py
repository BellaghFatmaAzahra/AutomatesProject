"""Interface graphique (Tkinter) : `python main.py gui` ou `python interface.py`.

Le dessin est fait directement sur un Canvas : aucune dependance externe.
Version relookee : theme clair moderne, cartes, boutons accentues,
journal colore, etats avec ombre portee et legende integree.
"""
import os
import re
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import dessin
from affichage import description
from automate import AFD, AutomateError, charger, depuis_dict, sauvegarder
from conversion import afn_vers_afd
from equivalence import equivalents, equivalents_par_minimisation
from minimisation import minimiser

DOSSIER = os.path.dirname(os.path.abspath(__file__))
EXEMPLES = os.path.join(DOSSIER, "exemples")

# ----------------------------------------------------------------- palette
BG = "#f3f4f8"          # fond de la fenetre
CARTE = "#ffffff"       # fond des cartes
BORD = "#e3e6ee"        # bordures fines
TEXTE = "#1f2937"
GRIS = "#6b7280"
PRIMAIRE = "#4f46e5"    # indigo
PRIMAIRE_SOMBRE = "#4338ca"
PRIMAIRE_CLAIR = "#eef0ff"
OK, OK_FOND = "#15803d", "#dcfce7"
KO, KO_FOND = "#b91c1c", "#fee2e2"
ARETE = "#64748b"
ETIQUETTE = "#4338ca"
INITIAL = "#e11d48"
COURANT_FOND, COURANT_BORD = "#fde68a", "#d97706"
COULEUR_COURANT = COURANT_FOND  # compat. avec l'ancienne version

# ----------------------------------------------------------------- polices
if sys.platform.startswith("win"):
    SANS, MONO = "Segoe UI", "Consolas"
elif sys.platform == "darwin":
    SANS, MONO = "Helvetica Neue", "Menlo"
else:
    SANS, MONO = "DejaVu Sans", "DejaVu Sans Mono"


def affiche_mot(m):
    return repr(m) if m else "ε (mot vide)"


def fmt(ensemble):
    return "{" + ", ".join(sorted(ensemble)) + "}" if ensemble else "∅ (aucun état)"


def appliquer_style(racine):
    """Configure le theme ttk (clam) avec la palette ci-dessus."""
    s = ttk.Style(racine)
    s.theme_use("clam")
    racine.configure(bg=BG)
    s.configure(".", background=BG, foreground=TEXTE, font=(SANS, 10))
    s.configure("TFrame", background=BG)
    s.configure("Carte.TFrame", background=CARTE, bordercolor=BORD,
                lightcolor=BORD, darkcolor=BORD, relief="solid", borderwidth=1)
    s.configure("Carte.TLabel", background=CARTE, foreground=TEXTE)
    s.configure("CarteTitre.TLabel", background=CARTE, foreground=PRIMAIRE,
                font=(SANS, 10, "bold"))
    s.configure("Aide.TLabel", background=CARTE, foreground=GRIS, font=(SANS, 9))
    s.configure("Statut.TLabel", background=BG, foreground=GRIS, font=(SANS, 9))
    s.configure("Titre.TLabel", background=BG, foreground=TEXTE, font=(SANS, 14, "bold"))

    # boutons secondaires
    s.configure("TButton", background="#f1f2f9", foreground=TEXTE, bordercolor=BORD,
                lightcolor="#f1f2f9", darkcolor="#f1f2f9", focuscolor="#f1f2f9",
                padding=(10, 6), relief="flat", font=(SANS, 10))
    s.map("TButton", background=[("active", PRIMAIRE_CLAIR), ("pressed", "#dfe2fb")],
          lightcolor=[("active", PRIMAIRE_CLAIR)], darkcolor=[("active", PRIMAIRE_CLAIR)],
          bordercolor=[("active", PRIMAIRE)])
    # bouton principal
    s.configure("Accent.TButton", background=PRIMAIRE, foreground="white",
                bordercolor=PRIMAIRE, lightcolor=PRIMAIRE, darkcolor=PRIMAIRE,
                focuscolor=PRIMAIRE, padding=(10, 7), font=(SANS, 10, "bold"))
    s.map("Accent.TButton", background=[("active", PRIMAIRE_SOMBRE), ("pressed", "#3730a3")],
          lightcolor=[("active", PRIMAIRE_SOMBRE)], darkcolor=[("active", PRIMAIRE_SOMBRE)],
          bordercolor=[("active", PRIMAIRE_SOMBRE)])

    s.configure("TEntry", fieldbackground="white", bordercolor=BORD, lightcolor=BORD,
                darkcolor=BORD, padding=6)
    s.map("TEntry", bordercolor=[("focus", PRIMAIRE)], lightcolor=[("focus", PRIMAIRE)],
          darkcolor=[("focus", PRIMAIRE)])
    s.configure("TCombobox", fieldbackground="white", background="white",
                bordercolor=BORD, lightcolor=BORD, darkcolor=BORD, arrowcolor=PRIMAIRE,
                padding=5)
    s.map("TCombobox", fieldbackground=[("readonly", "white")],
          bordercolor=[("focus", PRIMAIRE)])
    s.configure("Vertical.TScrollbar", background="#d8dbe6", troughcolor=CARTE,
                bordercolor=CARTE, arrowcolor=GRIS, relief="flat")
    racine.option_add("*TCombobox*Listbox.font", (SANS, 10))
    racine.option_add("*TCombobox*Listbox.selectBackground", PRIMAIRE)


class Carte(ttk.Frame):
    """Bloc blanc avec bordure fine et titre colore."""

    def __init__(self, parent, titre, numero=None):
        super().__init__(parent, style="Carte.TFrame", padding=(14, 10, 14, 14))
        entete = ttk.Frame(self, style="Carte.TFrame")
        entete.configure(borderwidth=0)
        entete.pack(fill="x", pady=(0, 8))
        if numero is not None:
            tk.Label(entete, text=str(numero), bg=PRIMAIRE, fg="white", width=2,
                     font=(SANS, 9, "bold")).pack(side="left", padx=(0, 8))
        ttk.Label(entete, text=titre.upper(), style="CarteTitre.TLabel").pack(side="left")
        self.corps = ttk.Frame(self, style="Carte.TFrame")
        self.corps.configure(borderwidth=0)
        self.corps.pack(fill="x")


class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Automates finis — Master 1 IiA")
        self.geometry("1280x820")
        self.minsize(1020, 680)
        appliquer_style(self)
        self.automate, self.nom = None, ""
        self.historique = []
        self.courants, self.sim = set(), None
        self._menu()
        self._widgets()
        exemples = self.liste_exemples()
        if exemples:
            self.combo.set(exemples[0])
            self.charger_exemple()
        self.lift()
        self.attributes("-topmost", True)
        self.after(400, lambda: self.attributes("-topmost", False))

    # ------------------------------------------------------------ construction
    def _menu(self):
        barre = tk.Menu(self)
        fichier = tk.Menu(barre, tearoff=0)
        fichier.add_command(label="Ouvrir un fichier JSON…", command=self.ouvrir)
        fichier.add_command(label="Nouvel automate…", command=self.nouveau)
        fichier.add_command(label="Enregistrer sous…", command=self.enregistrer)
        fichier.add_command(label="Exporter le dessin (.ps)…", command=self.exporter)
        fichier.add_separator()
        fichier.add_command(label="Quitter", command=self.destroy)
        barre.add_cascade(label="Fichier", menu=fichier)
        self.config(menu=barre)

    def _widgets(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # --- bandeau de titre
        entete = tk.Frame(self, bg=PRIMAIRE, height=64)
        entete.grid(row=0, column=0, sticky="ew")
        entete.grid_propagate(False)
        tk.Label(entete, text="◎", bg=PRIMAIRE, fg="white",
                 font=(SANS, 26)).pack(side="left", padx=(20, 10))
        bloc_titre = tk.Frame(entete, bg=PRIMAIRE)
        bloc_titre.pack(side="left", pady=8)
        tk.Label(bloc_titre, text="Automates finis", bg=PRIMAIRE, fg="white",
                 font=(SANS, 16, "bold")).pack(anchor="w")
        tk.Label(bloc_titre, text="Conversion · minimisation · test de mots · équivalence",
                 bg=PRIMAIRE, fg="#c7c9ff", font=(SANS, 9)).pack(anchor="w")

        # --- corps
        corps = ttk.Frame(self)
        corps.grid(row=1, column=0, sticky="nsew")
        corps.columnconfigure(1, weight=1)
        corps.rowconfigure(0, weight=1)
        gauche = ttk.Frame(corps, padding=(14, 14, 8, 8))
        gauche.grid(row=0, column=0, sticky="ns")
        droite = ttk.Frame(corps, padding=(6, 14, 14, 8))
        droite.grid(row=0, column=1, sticky="nsew")
        droite.columnconfigure(0, weight=1)
        droite.rowconfigure(1, weight=1)

        def carte(titre, n):
            c = Carte(gauche, titre, n)
            c.pack(fill="x", pady=(0, 12))
            return c.corps

        # 1. automate
        f = carte("Automate", 1)
        ttk.Label(f, text="Exemples", style="Aide.TLabel").pack(anchor="w")
        self.combo = ttk.Combobox(f, values=self.liste_exemples(), state="readonly", width=30)
        self.combo.pack(fill="x", pady=(2, 8))
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.charger_exemple())
        ttk.Button(f, text="📂  Ouvrir un fichier…", command=self.ouvrir).pack(fill="x", pady=2)
        ttk.Button(f, text="＋  Nouvel automate…", command=self.nouveau).pack(fill="x", pady=2)
        ttk.Button(f, text="💾  Enregistrer sous…", command=self.enregistrer).pack(fill="x", pady=2)

        # 2. transformations
        f = carte("Transformations", 2)
        ttk.Button(f, text="AFN → AFD  (sous-ensembles)", style="Accent.TButton",
                   command=self.convertir).pack(fill="x", pady=2)
        ttk.Button(f, text="Minimiser  (Moore)", style="Accent.TButton",
                   command=self.minimiser).pack(fill="x", pady=2)
        ttk.Button(f, text="↩  Revenir à l'automate précédent",
                   command=self.annuler).pack(fill="x", pady=(6, 2))

        # 3. test de mots
        f = carte("Tester un mot", 3)
        ttk.Label(f, text="Mot  (vide, - ou eps = mot vide)", style="Aide.TLabel").pack(anchor="w")
        self.entree = ttk.Entry(f, font=(MONO, 12))
        self.entree.pack(fill="x", pady=(2, 8))
        self.entree.bind("<Return>", lambda e: self.tester())
        self.entree.bind("<KeyRelease>", lambda e: self.mot_modifie())
        rangee = ttk.Frame(f, style="Carte.TFrame")
        rangee.configure(borderwidth=0)
        rangee.pack(fill="x")
        rangee.columnconfigure((0, 1), weight=1)
        ttk.Button(rangee, text="Tester", style="Accent.TButton",
                   command=self.tester).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(rangee, text="Pas à pas ▶",
                   command=self.pas_a_pas).grid(row=0, column=1, sticky="ew", padx=(3, 0))
        self.resultat = tk.Label(f, text="", font=(SANS, 13, "bold"), bg=CARTE, pady=7)
        self.resultat.pack(fill="x", pady=(10, 0))

        # 4. equivalence
        f = carte("Équivalence", 4)
        ttk.Button(f, text="⇄  Comparer avec un autre automate…",
                   command=self.comparer).pack(fill="x")

        # --- zone de dessin + journal
        self.titre = ttk.Label(droite, text="", style="Titre.TLabel")
        self.titre.grid(row=0, column=0, sticky="w", pady=(0, 8))

        cadre = tk.Frame(droite, bg=BORD, padx=1, pady=1)
        cadre.grid(row=1, column=0, sticky="nsew")
        self.canvas = tk.Canvas(cadre, bg="#fbfbfe", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.dessiner())

        cadre_log = tk.Frame(droite, bg=BORD, padx=1, pady=1)
        cadre_log.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        cadre_log.columnconfigure(0, weight=1)
        self.log = tk.Text(cadre_log, height=12, font=(MONO, 10), state="disabled",
                           wrap="none", bg="#1e1e2e", fg="#cdd6f4", relief="flat",
                           padx=12, pady=8, insertbackground="white", borderwidth=0,
                           selectbackground="#45475a")
        defil = ttk.Scrollbar(cadre_log, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=defil.set)
        self.log.grid(row=0, column=0, sticky="ew")
        defil.grid(row=0, column=1, sticky="ns")
        self.log.tag_configure("ok", foreground="#a6e3a1", font=(MONO, 10, "bold"))
        self.log.tag_configure("ko", foreground="#f38ba8", font=(MONO, 10, "bold"))
        self.log.tag_configure("info", foreground="#89b4fa")
        self.log.tag_configure("titre", foreground="#f9e2af", font=(MONO, 10, "bold"))

        # --- barre de statut
        self.statut = tk.StringVar(value="Prêt.")
        ttk.Label(self, textvariable=self.statut, style="Statut.TLabel",
                  padding=(16, 2, 16, 6)).grid(row=2, column=0, sticky="w")

    # ------------------------------------------------------------ utilitaires
    def liste_exemples(self):
        if not os.path.isdir(EXEMPLES):
            return []
        return sorted(f[:-5] for f in os.listdir(EXEMPLES) if f.endswith(".json"))

    def ecrire(self, texte, effacer=False):
        self.log.configure(state="normal")
        if effacer:
            self.log.delete("1.0", "end")
        for ligne in texte.split("\n"):
            tag = None
            if "ACCEPTÉ" in ligne or "ÉQUIVALENTS" in ligne:
                tag = "ok"
            elif "REJETÉ" in ligne or "DIFFÉRENTS" in ligne:
                tag = "ko"
            elif ligne.startswith(("→", "Retour", "Pas à pas", "Construction", "Minimisation",
                                   "Équivalence")):
                tag = "titre"
            elif ligne.lstrip().startswith(("lu ", "départ", "Contre-exemple")):
                tag = "info"
            self.log.insert("end", ligne + "\n", tag or ())
        self.log.see("end")
        self.log.configure(state="disabled")

    def erreur(self, e):
        self.statut.set("Erreur : " + str(e))
        messagebox.showerror("Erreur", str(e))

    def badge(self, ok):
        """Affiche le resultat (ACCEPTE / REJETE) dans un badge colore."""
        if ok is None:
            self.resultat.config(text="", bg=CARTE)
        elif ok:
            self.resultat.config(text="✔  ACCEPTÉ", fg=OK, bg=OK_FOND)
        else:
            self.resultat.config(text="✘  REJETÉ", fg=KO, bg=KO_FOND)

    def definir(self, a, nom, empiler=True):
        if empiler and self.automate is not None:
            self.historique.append((self.automate, self.nom))
        self.automate, self.nom = a, nom
        self.sim, self.courants = None, set()
        self.badge(None)
        genre = "AFD" if isinstance(a, AFD) or a.est_deterministe() else "AFN"
        nb = sum(len(v) for v in a.transitions.values())
        self.titre.config(text=f"{nom}   ·   {genre}  ·  {len(a.etats)} états  ·  {nb} transitions")
        self.statut.set(f"Automate « {nom} » chargé ({genre}).")
        self.dessiner()

    def mot_saisi(self):
        m = self.entree.get().strip()
        return "" if m in ("-", "eps", "ε") else m

    # ------------------------------------------------------------ fichiers
    def charger_exemple(self):
        nom = self.combo.get()
        try:
            a = charger(os.path.join(EXEMPLES, nom + ".json"))
        except Exception as e:
            return self.erreur(e)
        self.historique.clear()
        self.definir(a, nom, empiler=False)
        self.ecrire(description(a), effacer=True)

    def ouvrir(self):
        chemin = filedialog.askopenfilename(
            initialdir=EXEMPLES, filetypes=[("Automate JSON", "*.json")])
        if not chemin:
            return
        try:
            a = charger(chemin)
        except Exception as e:
            return self.erreur(e)
        self.definir(a, os.path.splitext(os.path.basename(chemin))[0])
        self.ecrire(description(a), effacer=True)

    def enregistrer(self):
        if self.automate is None:
            return
        chemin = filedialog.asksaveasfilename(
            initialdir=EXEMPLES, defaultextension=".json",
            filetypes=[("Automate JSON", "*.json")])
        if chemin:
            sauvegarder(self.automate, chemin)
            self.ecrire(f"→ sauvegardé dans {chemin}")
            self.statut.set("Automate sauvegardé.")
            self.combo.config(values=self.liste_exemples())

    def exporter(self):
        chemin = filedialog.asksaveasfilename(defaultextension=".ps",
                                              filetypes=[("PostScript", "*.ps")])
        if chemin:
            self.canvas.postscript(file=chemin, colormode="color")
            self.ecrire(f"→ dessin exporté dans {chemin}")
            self.statut.set("Dessin exporté.")

    # ------------------------------------------------------------ transformations
    def convertir(self):
        if self.automate is None:
            return
        try:
            a = afn_vers_afd(self.automate)
        except Exception as e:
            return self.erreur(e)
        avant = len(self.automate.etats)
        self.definir(a, self.nom + " → AFD")
        self.ecrire(f"Construction des sous-ensembles : {avant} états → {len(a.etats)} états\n"
                    "(chaque état de l'AFD est un ensemble d'états de l'AFN)\n\n"
                    + description(a), effacer=True)

    def minimiser(self):
        if self.automate is None:
            return
        try:
            m = minimiser(self.automate)
        except Exception as e:
            return self.erreur(e)
        avant = len(self.automate.etats)
        self.definir(m, self.nom + " (min)")
        self.ecrire(f"Minimisation (Moore) : {avant} états → {len(m.etats)} états\n\n"
                    + description(m), effacer=True)

    def annuler(self):
        if not self.historique:
            self.ecrire("(aucun automate précédent)")
            self.statut.set("Aucun automate précédent.")
            return
        a, nom = self.historique.pop()
        self.definir(a, nom, empiler=False)
        self.ecrire(f"Retour à : {nom}\n\n" + description(a), effacer=True)

    # ------------------------------------------------------------ test de mots
    def mot_modifie(self):
        if self.sim is not None or self.courants:
            self.sim, self.courants = None, set()
            self.badge(None)
            self.dessiner()

    def tester(self):
        if self.automate is None:
            return
        self.sim, self.courants = None, set()
        mot = self.mot_saisi()
        ok = self.automate.accepte(mot)
        self.badge(ok)
        self.ecrire(f"{affiche_mot(mot):<24} → {'ACCEPTÉ' if ok else 'REJETÉ'}")
        self.dessiner()

    def pas_a_pas(self):
        a = self.automate
        if a is None:
            return
        mot = self.mot_saisi()
        if self.sim is None or self.sim["mot"] != mot or self.sim["fini"]:
            self.sim = {"mot": mot, "i": 0, "fini": False}
            self.courants = a.fermeture_epsilon({a.initial})
            self.badge(None)
            self.ecrire(f"Pas à pas sur {affiche_mot(mot)}\n  départ      : états {fmt(self.courants)}")
        else:
            s = mot[self.sim["i"]]
            self.courants = a.pas(self.courants, s) if s in a.alphabet else set()
            self.sim["i"] += 1
            self.ecrire(f"  lu {s!r:<8}: états {fmt(self.courants)}")
        i = self.sim["i"]
        if i == len(mot) or not self.courants:
            self.sim["fini"] = True
            ok = i == len(mot) and bool(self.courants & a.finals)
            self.badge(ok)
            self.ecrire("  → " + ("ACCEPTÉ" if ok else "REJETÉ") + "\n")
        self.dessiner()

    # ------------------------------------------------------------ equivalence
    def comparer(self):
        if self.automate is None:
            return
        chemin = filedialog.askopenfilename(
            title="Choisir le second automate", initialdir=EXEMPLES,
            filetypes=[("Automate JSON", "*.json")])
        if not chemin:
            return
        try:
            autre = charger(chemin)
            eq, contre = equivalents(self.automate, autre)
            eq2 = equivalents_par_minimisation(self.automate, autre)
        except Exception as e:
            return self.erreur(e)
        nom2 = os.path.splitext(os.path.basename(chemin))[0]
        lignes = [f"Équivalence : « {self.nom} » et « {nom2} »",
                  f"  Méthode 1 (automate produit) : {'ÉQUIVALENTS' if eq else 'DIFFÉRENTS'}",
                  f"  Méthode 2 (minimisation)     : {'ÉQUIVALENTS' if eq2 else 'DIFFÉRENTS'}"]
        if not eq:
            lignes.append(f"  Contre-exemple le plus court : {affiche_mot(contre)}")
            lignes.append(f"    {self.nom} : {'accepte' if self.automate.accepte(contre) else 'rejette'}"
                          f" | {nom2} : {'accepte' if autre.accepte(contre) else 'rejette'}")
        self.ecrire("\n".join(lignes), effacer=True)
        self.statut.set("Comparaison terminée.")
        messagebox.showinfo("Équivalence", "\n".join(lignes))

    # ------------------------------------------------------------ creation
    def nouveau(self):
        EditeurAutomate(self, self.creer_depuis_editeur)

    def creer_depuis_editeur(self, d):
        a = depuis_dict(d)
        self.definir(a, "nouvel_automate")
        self.ecrire(description(a), effacer=True)

    # ------------------------------------------------------------ dessin
    def _fond_grille(self, w, h):
        c = self.canvas
        for x in range(14, w, 28):
            for y in range(14, h, 28):
                c.create_oval(x - 1, y - 1, x + 1, y + 1, fill="#e6e8f2", outline="")

    def _legende(self, w, h, gros):
        c = self.canvas
        x, y = 16, h - 22
        c.create_rectangle(8, h - 36, 520, h - 6, fill="white", outline=BORD)
        # initial
        c.create_line(x, y, x + 22, y, arrow=tk.LAST, fill=INITIAL, width=2.2,
                      arrowshape=(8, 10, 3))
        c.create_text(x + 28, y, anchor="w", text="initial", fill=GRIS, font=(SANS, 9))
        # final
        x += 100
        c.create_oval(x, y - 8, x + 16, y + 8, outline="#374151", width=1.5)
        c.create_oval(x + 3, y - 5, x + 13, y + 5, outline="#374151", width=1.5)
        c.create_text(x + 22, y, anchor="w", text="final (double cercle)", fill=GRIS,
                      font=(SANS, 9))
        # courants
        x += 170
        c.create_oval(x, y - 8, x + 16, y + 8, fill=COURANT_FOND, outline=COURANT_BORD, width=1.5)
        c.create_text(x + 22, y, anchor="w", text="états courants (pas à pas)", fill=GRIS,
                      font=(SANS, 9))
        if gros:
            c.create_text(w - 12, 12, anchor="ne", fill=GRIS, font=(SANS, 9, "italic"),
                          text="Grand automate : étiquettes masquées — voir le tableau ci-dessous.")

    def dessiner(self):
        c = self.canvas
        c.delete("all")
        a = self.automate
        if a is None:
            return
        w, h = max(c.winfo_width(), 300), max(c.winfo_height(), 300)
        self._fond_grille(w, h)
        # on laisse de la place a la legende en bas
        pos, r = dessin.mise_en_page(a, w, h - 40)
        taille = dessin.taille_police(r)
        police = (SANS, taille, "bold")
        etiquettes = dessin.aretes(a)
        gros = len(a.etats) > 12      # grand automate : traits plus discrets

        for (p, q), label in etiquettes.items():
            if p == q:
                pts, pl = dessin.geometrie_boucle(*pos[p], r)
            else:
                pts, pl = dessin.geometrie_arete(pos[p], pos[q], r, (q, p) in etiquettes)
            c.create_line(*[v for pt in pts for v in pt], smooth=len(pts) > 2,
                          arrow=tk.LAST, arrowshape=(8, 10, 3) if gros else (10, 12, 4),
                          width=1 if gros else 1.8, fill="#c3c8d6" if gros else ARETE,
                          capstyle="round")
            if not gros:
                t = c.create_text(*pl, text=label, font=(SANS, max(8, taille), "bold"),
                                  fill=ETIQUETTE)
                x0, y0, x1, y1 = c.bbox(t)
                fond = c.create_rectangle(x0 - 4, y0 - 1, x1 + 4, y1 + 1, fill="white",
                                          outline="#dfe3f5")
                c.tag_lower(fond, t)

        # fleche de l'etat initial
        x, y, ux, uy = pos[a.initial]
        pts = dessin.geometrie_initial(x, y, ux, uy, r)
        c.create_line(*[v for pt in pts for v in pt], arrow=tk.LAST,
                      arrowshape=(10, 12, 4), width=2.6, fill=INITIAL, capstyle="round")

        # etats (ombre portee, puis cercle)
        for q, (x, y, _, _) in pos.items():
            courant = q in self.courants
            c.create_oval(x - r + 3, y - r + 4, x + r + 3, y + r + 4,
                          fill="#e3e5ee", outline="")
            c.create_oval(x - r, y - r, x + r, y + r,
                          fill=COURANT_FOND if courant else "white",
                          outline=COURANT_BORD if courant else PRIMAIRE_SOMBRE, width=2.4)
            if q in a.finals:
                c.create_oval(x - r + 5, y - r + 5, x + r - 5, y + r - 5,
                              outline=COURANT_BORD if courant else PRIMAIRE_SOMBRE, width=2)
            c.create_text(x, y, text=q, font=police, fill=TEXTE)

        self._legende(w, h, gros)


class EditeurAutomate(tk.Toplevel):
    """Fenetre de saisie d'un nouvel automate."""

    def __init__(self, parent, rappel):
        super().__init__(parent)
        self.title("Nouvel automate")
        self.configure(bg=BG)
        self.rappel = rappel
        self.transient(parent)
        self.resizable(False, False)

        tk.Label(self, text="Nouvel automate", bg=PRIMAIRE, fg="white",
                 font=(SANS, 13, "bold"), anchor="w", padx=16, pady=10).pack(fill="x")

        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        self.champs = {}
        for i, (cle, titre, defaut) in enumerate([
                ("etats", "États (séparés par des virgules)", "q0, q1, q2"),
                ("alphabet", "Alphabet (ex : a, b)", "a, b"),
                ("initial", "État initial", "q0"),
                ("finals", "États finals", "q2")]):
            ttk.Label(f, text=titre).grid(row=i, column=0, sticky="w", pady=4)
            e = ttk.Entry(f, width=34, font=(MONO, 11))
            e.insert(0, defaut)
            e.grid(row=i, column=1, pady=4, padx=(12, 0))
            self.champs[cle] = e
        ttk.Label(f, text="Transitions, une par ligne :\nsource  symbole  cible1 [cible2 …]\n"
                          "(écrire eps pour une transition ε)", justify="left",
                  foreground=GRIS).grid(row=4, column=0, sticky="nw", pady=(10, 0))
        self.trans = tk.Text(f, width=34, height=9, font=(MONO, 11), relief="flat",
                             highlightthickness=1, highlightbackground=BORD,
                             highlightcolor=PRIMAIRE, padx=8, pady=6)
        self.trans.grid(row=4, column=1, pady=(10, 0), padx=(12, 0))
        self.trans.insert("1.0", "q0 a q0 q1\nq0 b q0\nq1 b q2\nq2 a q2\nq2 b q2")
        boutons = ttk.Frame(f)
        boutons.grid(row=5, column=0, columnspan=2, pady=(16, 0), sticky="e")
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=4)
        ttk.Button(boutons, text="Créer", style="Accent.TButton",
                   command=self.valider).pack(side="left")
        self.grab_set()

    @staticmethod
    def _jetons(texte):
        return [t for t in re.split(r"[,\s]+", texte.strip()) if t]

    def valider(self):
        try:
            etats = self._jetons(self.champs["etats"].get())
            alphabet = sorted({ch for t in self._jetons(self.champs["alphabet"].get()) for ch in t})
            finals = self._jetons(self.champs["finals"].get())
            transitions = {}
            for ligne in self.trans.get("1.0", "end").splitlines():
                if not ligne.strip():
                    continue
                t = self._jetons(ligne)
                if len(t) < 3:
                    raise AutomateError(f"ligne de transition invalide : « {ligne} »")
                symbole = "" if t[1] in ("eps", "ε") else t[1]
                transitions.setdefault((t[0], symbole), set()).update(t[2:])
            self.rappel({
                "etats": etats, "alphabet": alphabet,
                "initial": self.champs["initial"].get().strip(), "finals": finals,
                "transitions": [[q, s, sorted(c)] for (q, s), c in transitions.items()]})
        except Exception as e:
            messagebox.showerror("Automate invalide", str(e), parent=self)
            return
        self.destroy()


def lancer():
    Application().mainloop()


if __name__ == "__main__":
    lancer()