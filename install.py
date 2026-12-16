"""Installateur - AstralIndustry"""
import shutil, subprocess, sys, threading, tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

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


def bouton(p, t, action, fond=CARTE):
    return tk.Button(p, text=t, command=action, bg=fond, fg=TXT, bd=0, activebackground=ACC,
                     activeforeground=TXT, cursor="hand2", font=("Segoe UI", 11, "bold"), padx=16, pady=8)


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
style = ttk.Style(); style.theme_use("clam")
style.configure("Horizontal.TProgressbar", background=ACC, troughcolor=CARTE, bordercolor=FOND,
                lightcolor=ACC, darkcolor=ACC)
barre = ttk.Progressbar(f, mode="indeterminate", length=480); barre.pack(pady=10)
etat = texte("Prêt à installer.")


def travail(dossier, faire_raccourci):
    try:
        dossier.mkdir(parents=True, exist_ok=True)
        options = {"creationflags": 0x08000000} if sys.platform == "win32" else {}
        subprocess.run([sys.executable, "-m", "pip", "install", "pillow"], check=True, capture_output=True, **options)
        if dossier != SOURCE:
            shutil.copy2(SOURCE / "app.py", dossier / "app.py")
        if faire_raccourci and sys.platform == "win32":
            q = lambda v: str(v).replace("'", "''")
            ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut("
                  "[Environment]::GetFolderPath('Desktop')+'\\Compagnon de souris.lnk');"
                  f"$s.TargetPath='{q(python)}';$s.Arguments='\"{q(dossier / 'app.py')}\"';$s.Save()")
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, **options)
        resultat.append("")
    except (OSError, subprocess.CalledProcessError) as e:
        resultat.append(str(e))


def suivre(dossier):
    if not resultat:
        return f.after(200, suivre, dossier)
    barre.stop()
    if resultat[0]:
        etat.config(text="Échec : " + resultat[0][:70], fg="#ef5777")
        action.config(state="normal", text="Réessayer")
        return
    barre.config(mode="determinate", value=100)
    etat.config(text="Installation terminée.", fg="#4fe0a8")

    def lancer():
        subprocess.Popen([str(python), str(dossier / "app.py")])
        f.destroy()

    action.config(state="normal", text="Lancer l'application", command=lancer)


def installer():
    resultat.clear()
    dossier = Path(choix.get()).expanduser().resolve()
    action.config(state="disabled", text="Installation...")
    etat.config(text="Téléchargement et copie des fichiers...", fg=DOUX)
    barre.config(mode="indeterminate"); barre.start(12)
    threading.Thread(target=travail, args=(dossier, raccourci.get()), daemon=True).start()
    suivre(dossier)


action = bouton(f, "Installer", installer, ACC)
action.pack(fill="x", pady=(12, 0))
f.mainloop()
