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

Cette licence couvre le logiciel « Compagnon de souris », son code source, son site web,
ses textes et ses éléments graphiques créés par AstralIndustry.

1. Autorisé : télécharger, installer et utiliser gratuitement le logiciel pour un usage
   personnel et non commercial.

2. Interdit sans autorisation écrite d'AstralIndustry :
   - copier, republier ou redistribuer le logiciel, le site ou leur code ;
   - les modifier ou créer une œuvre dérivée ;
   - les vendre ou les utiliser à des fins commerciales ;
   - retirer cette licence ou la mention « Droits réservés ».

3. Les droits accordés aux utilisateurs de GitHub par ses conditions d'utilisation
   (consulter et « forker » un dépôt public) restent applicables.

4. Les composants tiers (Python, Pillow) gardent leurs propres licences.
   Les images et sons ajoutés par l'utilisateur restent à leurs auteurs.

5. Le non-respect de cette licence met fin à l'autorisation d'utilisation et peut donner
   lieu à des poursuites.

6. Le logiciel est fourni « en l'état », sans garantie, dans les limites permises par la loi.
"""
accepte = []
choix_final = []


def ecran_licence(dossier):
    for w in f.winfo_children():
        w.destroy()
    texte("Licence d'utilisation", 20, TXT)
    zone = tk.Text(f, width=68, height=18, wrap="word", bg=CARTE, fg=TXT, relief="flat",
                   padx=14, pady=12, font=("Segoe UI", 10))
    zone.insert("1.0", LICENCE)
    zone.config(state="disabled")
    zone.pack(pady=10)
    coche = tk.BooleanVar(value=False)

    def valider():
        accepte.append(True)
        subprocess.Popen([str(python), str(dossier / "app.pyc")])
        f.destroy()

    valide = bouton(f, "Valider", valider, ACC, 480)
    tk.Checkbutton(f, text="Je respecte la licence", variable=coche, bg=FOND, fg=TXT, selectcolor=CARTE,
                   activebackground=FOND, activeforeground=TXT, font=("Segoe UI", 11),
                   command=lambda: valide.regler(actif=coche.get())).pack(anchor="w", pady=6)
    valide.pack(fill="x")
    valide.regler(actif=False)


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
