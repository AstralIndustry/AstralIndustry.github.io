"""Commande à taper : python install.py"""
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog

source = Path(__file__).resolve().parent
defaut = Path.home() / "CompagnonSouris"

fenetre = tk.Tk()
fenetre.title("Installation du Compagnon de souris")
fenetre.resizable(False, False)
choix = tk.StringVar(value=str(defaut))
valide = tk.BooleanVar(value=False)


def parcourir():
    chemin = filedialog.askdirectory(title="Où stocker les fichiers ?")
    if chemin:
        choix.set(str(Path(chemin) / "CompagnonSouris"))


def installer():
    valide.set(True)
    fenetre.quit()


tk.Label(fenetre, text="Où stocker les fichiers ?").pack(anchor="w", padx=12, pady=(12, 4))
tk.Entry(fenetre, textvariable=choix, width=55).pack(padx=12)
tk.Button(fenetre, text="Choisir un dossier", command=parcourir).pack(pady=6)
tk.Button(fenetre, text="Installer", command=installer).pack(pady=(0, 12))
fenetre.mainloop()
if not valide.get():
    sys.exit("Installation annulée.")
dossier = Path(choix.get()).expanduser().resolve()
fenetre.destroy()

try:
    dossier.mkdir(parents=True, exist_ok=True)
    print("Téléchargement de Pillow (gestion des images)...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
    if dossier != source:
        shutil.copy2(source / "app.py", dossier / "app.py")
except (OSError, subprocess.CalledProcessError) as erreur:
    sys.exit(f"Installation impossible : {erreur}")

# pythonw lance l'appli sans fenêtre de terminal (Windows)
python = Path(sys.executable)
sans_console = python.with_name("pythonw.exe")
if sans_console.exists():
    python = sans_console

if sys.platform == "win32":
    (dossier / "lancer.bat").write_text(
        f'@echo off\nstart "" "{python}" "%~dp0app.py"\n', encoding="mbcs")

subprocess.Popen([str(python), str(dossier / "app.py")])
print(f"Installé dans {dossier}. L'application est lancée, tu peux fermer le terminal.")
