"""Installateur - AstralIndustry"""
import py_compile, subprocess, sys, threading, tkinter as tk
from pathlib import Path
from tkinter import filedialog

SOURCE = Path(__file__).resolve().parent
FOND, CARTE, TXT, DOUX, ACC = "#0f1120", "#222640", "#f5f6ff", "#8f95bd", "#7c5cff"
python = Path(sys.executable)
if python.with_name("pythonw.exe").exists():
    python = python.with_name("pythonw.exe")

f = tk.Tk()
f.title("Installation - AstralIndustry"); f.configure(bg=FOND, padx=32, pady=24)
f.resizable(False, False); f.attributes("-alpha", 0.96)
choix = tk.StringVar(value=str(Path.home() / "CompagnonSouris"))
raccourci = tk.BooleanVar(value=True)
resultat = []


def texte(t, taille=10, couleur=DOUX):
    l = tk.Label(f, text=t, bg=FOND, fg=couleur, font=("Segoe UI", taille), justify="left")
    l.pack(anchor="w"); return l


def bouton(p, t, action, fond=CARTE, largeur=130):
    cv = tk.Canvas(p, width=largeur, height=42, bg=FOND, highlightthickness=0, cursor="hand2")
    cv.etat = {"texte": t, "action": action, "actif": True}

    def dessiner():
        l = max(cv.winfo_width(), largeur)
        cv.delete("all")
        col = fond if cv.etat["actif"] else CARTE
        cv.create_line(21, 21, l - 21, 21, width=40, capstyle="round", fill=col)
        cv.create_text(l / 2, 21, text=cv.etat["texte"], fill=TXT, font=("Segoe UI", 11, "bold"))

    def regler(**kw):
        cv.etat.update(kw); dessiner()

    cv.regler = regler
    cv.bind("<Configure>", lambda e: dessiner())
    cv.bind("<ButtonRelease-1>", lambda e: cv.etat["actif"] and cv.etat["action"]())
    return cv


texte("Compagnon de souris", 22, TXT)
texte("Par AstralIndustry")
texte("\nDossier d'installation", 11, TXT)
ligne = tk.Frame(f, bg=FOND); ligne.pack(fill="x", pady=6)
tk.Entry(ligne, textvariable=choix, width=46, bg=CARTE, fg=TXT, insertbackground=TXT, bd=8,
         relief="flat").pack(side="left")


def parcourir():
    c = filedialog.askdirectory()
    if c: choix.set(str(Path(c) / "CompagnonSouris"))


bouton(ligne, "Parcourir", parcourir).pack(side="left", padx=(8, 0))
tk.Checkbutton(f, text="Créer un raccourci sur le Bureau", variable=raccourci, bg=FOND, fg=TXT,
               selectcolor=CARTE, activebackground=FOND, activeforeground=TXT).pack(anchor="w", pady=8)
NOMS = ("Préparation du dossier", "Téléchargement de Pillow", "Copie des fichiers", "Raccourci")
lignes = [texte("○   " + n, 11) for n in NOMS]
barre = tk.Canvas(f, width=480, height=14, bg=FOND, highlightthickness=0); barre.pack(pady=(12, 2))
etat = texte("Prêt à installer.")
avance = [0, 0]  # étape en cours, pourcentage affiché


def peindre(p):
    barre.delete("all")
    barre.create_line(7, 7, 473, 7, width=10, capstyle="round", fill=CARTE)
    if p > 0:
        barre.create_line(7, 7, 7 + 466 * p / 100, 7, width=10, capstyle="round", fill=ACC)


def cocher(termine):
    for i, l in enumerate(lignes):
        if i < avance[0] or termine:
            l.config(text="✓   " + NOMS[i], fg="#4fe0a8")
        elif i == avance[0]:
            l.config(text="●   " + NOMS[i], fg=TXT)
        else:
            l.config(text="○   " + NOMS[i], fg=DOUX)


peindre(0)


def travail(dossier, faire_raccourci):
    try:
        dossier.mkdir(parents=True, exist_ok=True)
        avance[0] = 1
        options = {"creationflags": 0x08000000} if sys.platform == "win32" else {}
        subprocess.run([sys.executable, "-m", "pip", "install", "pillow"], check=True, capture_output=True, **options)
        avance[0] = 2
        cible = dossier / "app.pyc"
        for ancien in (cible, dossier / "app.py"):
            if dossier != SOURCE and ancien.exists():
                ancien.chmod(0o666)
                ancien.unlink()
        py_compile.compile(str(SOURCE / "app.py"), cfile=str(cible), dfile="app.py", doraise=True)
        if sys.platform == "win32":
            subprocess.run(["attrib", "+H", "+R", str(cible)], check=True, **options)
        avance[0] = 3
        if faire_raccourci and sys.platform == "win32":
            q = lambda v: str(v).replace("'", "''")
            ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut("
                  "[Environment]::GetFolderPath('Desktop')+'\\Compagnon de souris.lnk');"
                  f"$s.TargetPath='{q(python)}';$s.Arguments='\"{q(dossier / 'app.pyc')}\"';$s.Save()")
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, **options)
        resultat.append("")
    except (OSError, subprocess.CalledProcessError, py_compile.PyCompileError) as e:
        resultat.append(str(e))


LICENCE = """LICENCE PROPRIÉTAIRE - TOUS DROITS RÉSERVÉS
© 2026 AstralIndustry

1. OBJET
Cette licence couvre le logiciel « Compagnon de souris », son installateur, son code source,
son site web, ses textes, son logo et les éléments graphiques et sonores créés par AstralIndustry.

2. DÉFINITIONS
« Logiciel » désigne tous les éléments cités à l'article 1.
« Utilisateur » désigne toute personne qui installe ou utilise le Logiciel.

3. DROITS ACCORDÉS
L'Utilisateur reçoit un droit gratuit, non exclusif et non transférable d'installer et
d'utiliser le Logiciel pour un usage personnel et non commercial.

4. CE QUI EST INTERDIT SANS AUTORISATION ÉCRITE
- copier, republier, héberger ou redistribuer le Logiciel, le site ou leur code ;
- modifier le Logiciel ou créer une œuvre dérivée ;
- vendre, louer ou utiliser le Logiciel à des fins commerciales ;
- le présenter comme sa propre création ;
- retirer cette licence, le nom AstralIndustry ou la mention des droits réservés.
Les exceptions prévues par la loi restent applicables.

5. PROPRIÉTÉ
Le Logiciel reste la propriété d'AstralIndustry. L'installer ne transfère aucun droit
de propriété intellectuelle.

6. CONTENUS DE L'UTILISATEUR
Les dessins, images et sons ajoutés par l'Utilisateur restent à lui ou à leurs auteurs.
L'Utilisateur doit avoir le droit de les utiliser.

7. COMPOSANTS TIERS
Python, Pillow et les autres composants tiers gardent leurs propres licences.

8. GITHUB
Les droits accordés par les conditions d'utilisation de GitHub (consulter et « forker »
un dépôt public) restent applicables.

9. GARANTIE ET RESPONSABILITÉ
Le Logiciel est fourni « en l'état », sans garantie de fonctionnement continu ou sans erreur.
La responsabilité d'AstralIndustry est limitée dans la mesure permise par la loi.

10. FIN DE LA LICENCE
Le non-respect de la licence met fin au droit d'utiliser le Logiciel. L'Utilisateur doit
alors le supprimer. AstralIndustry peut engager les poursuites prévues par la loi.

11. DROIT APPLICABLE
La licence est soumise au droit français, sans priver l'Utilisateur des protections
obligatoires dont il bénéficie.
"""
CONDITIONS = """CONDITIONS D'UTILISATION - Compagnon de souris

1. ACCEPTATION
En validant, tu acceptes ces conditions. Si tu es mineur, demande l'accord d'un parent.

2. FONCTIONNEMENT
Le logiciel affiche un personnage qui suit la souris. Il détecte le clic gauche pour
jouer une animation. Il n'enregistre pas ce que tu tapes ni ce que tu fais à l'écran.

3. DONNÉES
L'application ne transmet pas de données à AstralIndustry. Tes réglages et fichiers
restent sur ton ordinateur. L'installation télécharge des fichiers depuis Internet
(GitHub et le dépôt de paquets Python), qui ont leurs propres règles de confidentialité.

4. BON USAGE
N'utilise pas le logiciel pour gêner ou tromper quelqu'un, et ne l'installe pas sur
l'ordinateur d'une autre personne sans son accord.

5. CONTENUS
N'importe pas d'images ou de sons illégaux ou que tu n'as pas le droit d'utiliser.

6. ARRÊT ET DÉSINSTALLATION
Le bouton STOP arrête le personnage. Pour désinstaller, supprime le dossier
d'installation et le raccourci.

7. MISES À JOUR
Ces conditions peuvent évoluer avec les nouvelles versions.
"""
accepte = []
choix_final = []


def ecran(titre, contenu, case, suite):
    for w in f.winfo_children():
        w.destroy()
    texte(titre, 20, TXT)
    cadre = tk.Frame(f, bg=CARTE)
    cadre.pack(pady=10)
    zone = tk.Text(cadre, width=66, height=17, wrap="word", bg=CARTE, fg=TXT, relief="flat",
                   padx=14, pady=12, font=("Segoe UI", 10))
    barre_cote = tk.Scrollbar(cadre, command=zone.yview, width=16)
    zone.config(yscrollcommand=barre_cote.set)
    barre_cote.pack(side="right", fill="y")
    zone.pack(side="left")
    zone.insert("1.0", contenu)
    zone.config(state="disabled")
    coche = tk.BooleanVar(value=False)
    valide = bouton(f, "Valider", suite, ACC, 480)
    tk.Checkbutton(f, text=case, variable=coche, bg=FOND, fg=TXT, selectcolor=CARTE,
                   activebackground=FOND, activeforeground=TXT, font=("Segoe UI", 11),
                   command=lambda: valide.regler(actif=coche.get())).pack(anchor="w", pady=6)
    valide.pack(fill="x")
    valide.regler(actif=False)


def ecran_licence(dossier):
    ecran("Licence d'utilisation", LICENCE, "Je respecte la licence",
          lambda: ecran_conditions(dossier))


def ecran_conditions(dossier):
    def ouvrir():
        accepte.append(True)
        subprocess.Popen([str(python), str(dossier / "app.pyc")])
        f.destroy()

    ecran("Conditions d'utilisation", CONDITIONS, "J'accepte les conditions d'utilisation", ouvrir)


def suivre(dossier):
    fini = bool(resultat) and not resultat[0]
    cible = 100 if fini else (10, 70, 85, 95)[avance[0]]
    avance[1] = min(cible, avance[1] + max(0.3, (cible - avance[1]) * 0.08))
    peindre(avance[1]); cocher(fini)
    if resultat and resultat[0]:
        etat.config(text="Échec : " + resultat[0][:70], fg="#ef5777")
        action.regler(texte="Réessayer", actif=True)
    elif fini and avance[1] >= 100:
        etat.config(text="100 %  -  Installation terminée", fg="#4fe0a8")
        f.after(800, ecran_licence, dossier)
    else:
        etat.config(text=f"{int(avance[1])} %", fg=DOUX)
        f.after(40, suivre, dossier)


def installer():
    resultat.clear(); avance[:] = [0, 0]
    dossier = Path(choix.get()).expanduser().resolve()
    choix_final[:] = [dossier]
    action.regler(texte="Installation en cours...", actif=False)
    threading.Thread(target=travail, args=(dossier, raccourci.get()), daemon=True).start()
    suivre(dossier)


action = bouton(f, "Installer", installer, ACC, 480)
action.pack(fill="x", pady=(12, 0))
f.mainloop()
if resultat == [""] and not accepte:  # licence refusée : on retire l'application
    cible = Path(choix_final[0]) / "app.pyc"
    if cible.exists():
        cible.chmod(0o666)
        cible.unlink()
sys.exit(0 if accepte else 1)
