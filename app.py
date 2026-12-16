"""Compagnon de souris : dessine ou importe un personnage, puis clique sur Start."""
import json
import math
import sys
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk

from PIL import Image, ImageDraw, ImageTk

DOSSIER = Path(__file__).resolve().parent
CONFIG = DOSSIER / "config.json"
DESSIN = DOSSIER / "mon_dessin.png"
CLE = "#ff00fe"  # couleur rendue invisible autour du personnage
TOILE = 320
WINDOWS = sys.platform == "win32"
if WINDOWS:
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

DEFAUT = {"taille": 96, "vitesse": 15, "decalage": 40, "repos": "rebond",
          "clic": "saut", "duree": 400, "retourner": True,
          "images": [], "images_clic": []}


class App:
    def __init__(self, root):
        self.root = root
        root.title("Compagnon de souris")
        root.resizable(False, False)
        self.cfg = dict(DEFAUT)
        try:
            self.cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
        self.couleur = "#222222"
        self.overlay = None
        self.dernier = None
        self.dessin = Image.new("RGBA", (TOILE, TOILE))
        if DESSIN.exists():
            self.dessin = Image.open(DESSIN).convert("RGBA").resize((TOILE, TOILE))
        self.interface()
        self.rafraichir()
        root.protocol("WM_DELETE_WINDOW", self.quitter)

    def interface(self):
        self.bouton = tk.Button(self.root, text="Start", command=self.basculer,
                                bg="#1f9d55", fg="white", font=("Segoe UI", 16, "bold"))
        self.bouton.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        self.toile = tk.Canvas(self.root, width=TOILE, height=TOILE, bg="white", cursor="pencil")
        self.toile.grid(row=1, column=0, padx=10)
        self.toile.bind("<Button-1>", self.tracer)
        self.toile.bind("<B1-Motion>", self.tracer)
        self.toile.bind("<ButtonRelease-1>", lambda e: setattr(self, "dernier", None))

        p = ttk.Frame(self.root)
        p.grid(row=1, column=1, sticky="n", padx=10)
        self.vars = {}

        def ligne(texte, widget):
            ttk.Label(p, text=texte).pack(anchor="w")
            widget.pack(fill="x", pady=(0, 6))

        for cle, texte, mini, maxi in (("taille", "Taille", 32, 256), ("vitesse", "Vitesse de suivi", 2, 100),
                                       ("decalage", "Distance du curseur", 0, 150),
                                       ("duree", "Durée du clic (ms)", 100, 1500)):
            v = self.vars[cle] = tk.IntVar(value=self.cfg[cle])
            ligne(texte, tk.Scale(p, from_=mini, to=maxi, orient="horizontal", variable=v, length=190))
        for cle, texte, choix in (("repos", "Animation au repos", ["aucune", "rebond", "balancement", "respiration"]),
                                  ("clic", "Animation au clic", ["aucune", "saut", "rotation", "écrasement", "tremblement"])):
            v = self.vars[cle] = tk.StringVar(value=self.cfg[cle])
            ligne(texte, ttk.Combobox(p, textvariable=v, values=choix, state="readonly"))
        self.vars["retourner"] = tk.BooleanVar(value=self.cfg["retourner"])
        ttk.Checkbutton(p, text="Se tourne selon la direction", variable=self.vars["retourner"]).pack(anchor="w")

        outils = ttk.Frame(self.root)
        outils.grid(row=2, column=0, columnspan=2, pady=10)
        self.epaisseur = tk.IntVar(value=10)
        for texte, action in (("Couleur", self.choisir_couleur), ("Gomme", lambda: setattr(self, "couleur", None)),
                              ("Effacer", self.effacer),
                              ("Importer images", lambda: self.importer("images")),
                              ("Images au clic", lambda: self.importer("images_clic")),
                              ("Utiliser mon dessin", self.utiliser_dessin)):
            ttk.Button(outils, text=texte, command=action).pack(side="left", padx=2)
        tk.Scale(outils, from_=2, to=40, orient="horizontal", variable=self.epaisseur).pack(side="left")

    # --- dessin et import ---
    def tracer(self, e):
        x0, y0 = self.dernier or (e.x, e.y)
        r = self.epaisseur.get() / 2
        d = ImageDraw.Draw(self.dessin)
        encre = self.couleur or (0, 0, 0, 0)
        d.line((x0, y0, e.x, e.y), fill=encre, width=int(2 * r))
        d.ellipse((e.x - r, e.y - r, e.x + r, e.y + r), fill=encre)
        self.dernier = (e.x, e.y)
        self.rafraichir()

    def rafraichir(self):
        self.apercu = ImageTk.PhotoImage(self.dessin)
        self.toile.delete("all")
        self.toile.create_image(0, 0, image=self.apercu, anchor="nw")

    def choisir_couleur(self):
        c = colorchooser.askcolor()[1]
        if c:
            self.couleur = c

    def effacer(self):
        self.dessin = Image.new("RGBA", (TOILE, TOILE))
        self.rafraichir()

    def importer(self, cle):
        fichiers = filedialog.askopenfilenames(
            title="Choisis une ou plusieurs images (plusieurs = animation)",
            filetypes=[("Images", "*.png *.gif *.jpg *.jpeg *.webp *.bmp")])
        if fichiers:
            self.cfg[cle] = list(fichiers)
            self.sauver()

    def utiliser_dessin(self):
        self.dessin.save(DESSIN)
        self.cfg["images"] = [str(DESSIN)]
        self.cfg["images_clic"] = []
        self.sauver()

    def sauver(self):
        for cle, v in self.vars.items():
            self.cfg[cle] = v.get()
        CONFIG.write_text(json.dumps(self.cfg, indent=2), encoding="utf-8")

    # --- personnage à l'écran ---
    def charger(self, chemins):
        images = []
        for chemin in chemins:
            try:
                im = Image.open(chemin)
                for i in range(getattr(im, "n_frames", 1)):  # GIF animés inclus
                    im.seek(i)
                    images.append(im.convert("RGBA"))
            except OSError:
                messagebox.showwarning("Image illisible", chemin)
        return images

    def basculer(self):
        if self.overlay:
            self.arreter()
            return
        self.sauver()
        self.normales = self.charger(self.cfg["images"])
        if not self.normales:
            if not self.dessin.getbbox():
                messagebox.showinfo("Aucun personnage", "Dessine ou importe une image d'abord.")
                return
            self.normales = [self.dessin.copy()]
        self.au_clic = self.charger(self.cfg["images_clic"])
        t = self.cfg["taille"]
        for im in self.normales + self.au_clic:
            im.thumbnail((t, t))
        self.cote = t * 2
        o = self.overlay = tk.Toplevel(self.root)
        o.overrideredirect(True)
        o.attributes("-topmost", True)
        fond = CLE if WINDOWS else "white"
        if WINDOWS:
            o.attributes("-transparentcolor", CLE)
        self.vue = tk.Label(o, bg=fond, bd=0)
        self.vue.pack()
        self.x, self.y = map(float, o.winfo_pointerxy())
        self.t = 0
        self.debut_clic = None
        self.appuye = False
        self.gauche = False
        if WINDOWS:  # les clics traversent le personnage
            o.update_idletasks()
            u = ctypes.windll.user32
            h = u.GetParent(o.winfo_id())
            u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x80000 | 0x20)
        self.bouton.config(text="Stop", bg="#c0392b")
        self.root.iconify()
        self.animer()

    def animer(self):
        if not self.overlay:
            return
        c = self.cfg
        self.t += 30
        mx, my = self.overlay.winfo_pointerxy()
        cible_x, cible_y = mx + c["decalage"], my + c["decalage"]
        k = c["vitesse"] / 100
        dx = cible_x - self.x
        self.x += dx * k
        self.y += (cible_y - self.y) * k
        if abs(dx) > 3:
            self.gauche = dx < 0

        if WINDOWS:  # détecte les clics partout sur l'écran
            bas = bool(ctypes.windll.user32.GetAsyncKeyState(1) & 0x8000)
            if bas and not self.appuye:
                self.debut_clic = self.t
            self.appuye = bas

        p = None  # avancement de l'animation de clic, de 0 à 1
        if self.debut_clic is not None:
            p = (self.t - self.debut_clic) / c["duree"]
            if p >= 1:
                p = self.debut_clic = None

        images = self.au_clic if p is not None and self.au_clic else self.normales
        im = images[(self.t // 120) % len(images)]
        if c["retourner"] and self.gauche:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)

        ox = oy = angle = 0
        sx = sy = 1.0
        onde = math.sin(self.t / 200)
        if c["repos"] == "rebond":
            oy = -abs(onde) * 8
        elif c["repos"] == "balancement":
            angle = onde * 10
        elif c["repos"] == "respiration":
            sx = sy = 1 + onde * 0.06
        if p is not None:
            arc = math.sin(p * math.pi)
            if c["clic"] == "saut":
                oy -= arc * c["taille"] * 0.4
            elif c["clic"] == "rotation":
                angle = p * 360
            elif c["clic"] == "écrasement":
                sx, sy = 1 + arc * 0.3, 1 - arc * 0.4
            elif c["clic"] == "tremblement":
                ox = math.sin(p * 40) * 8

        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))))
        if angle:
            im = im.rotate(angle, expand=True)
        masque = im.getchannel("A").point(lambda a: 255 if a > 127 else 0)
        cadre = Image.new("RGB", (self.cote, self.cote), CLE if WINDOWS else "white")
        cadre.paste(im, (int((self.cote - im.width) / 2 + ox), int((self.cote - im.height) / 2 + oy)), masque)
        self.photo = ImageTk.PhotoImage(cadre)
        self.vue.config(image=self.photo)
        self.overlay.geometry(f"+{int(self.x - self.cote / 2)}+{int(self.y - self.cote / 2)}")
        self.root.after(30, self.animer)

    def arreter(self):
        self.overlay.destroy()
        self.overlay = None
        self.bouton.config(text="Start", bg="#1f9d55")

    def quitter(self):
        self.sauver()
        self.root.destroy()


if __name__ == "__main__":
    racine = tk.Tk()
    App(racine)
    racine.mainloop()
