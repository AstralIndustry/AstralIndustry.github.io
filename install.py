"""Commande à taper : python install.py"""
import shutil
import subprocess
import sys
from pathlib import Path

source = Path(__file__).resolve().parent
defaut = Path.home() / "CompagnonSouris"

reponse = input(f"Où stocker les fichiers ? (Entrée = {defaut}) : ").strip().strip('"')
dossier = Path(reponse).expanduser().resolve() if reponse else defaut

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
