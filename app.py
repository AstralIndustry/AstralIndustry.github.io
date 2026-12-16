"""Compagnon de souris : choisis un personnage, clique sur Lancer."""
import json
import math
import sys
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox

from PIL import Image, ImageDraw, ImageTk

DOSSIER = Path(__file__).resolve().parent
CONFIG = DOSSIER / "reglages.json"
DESSIN = DOSSIER / "mon_dessin.png"
WINDOWS = sys.platform == "win32"
if WINDOWS:
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

FOND, CARTE, TEXTE, DOUX, ACCENT, STOP, CLE = (
    "#171a2b", "#232742", "#f4f5ff", "#a5a9c9", "#6c5ce7", "#e0526e", "#ff00fe")
POLICE = "Segoe UI"


def personnage(nom):
    im = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(im)
    noir = "#20223a"
    if nom == "Chat":
        d.polygon([(45, 120), (55, 25), (120, 75)], fill="#ffa94d")
        d.polygon([(211, 120), (201, 25), (136, 75)], fill="#ffa94d")
        d.ellipse((35, 60, 221, 235), fill="#ffa94d")
        for y in (165, 185):
            d.line((20, y - 8, 80, y), fill=noir, width=4)
            d.line((176, y, 236, y - 8), fill=noir, width=4)
        d.polygon([(118, 160), (138, 160), (128, 172)], fill="#e0526e")
    elif nom == "Fantôme":
        d.ellipse((40, 25, 216, 200), fill="#e8eaff")
        d.rectangle((40, 112, 216, 205), fill="#e8eaff")
        for x in (40, 99, 157):
            d.ellipse((x, 175, x + 59, 235), fill="#e8eaff")
    else:  # Blob
        d.ellipse((28, 60, 228, 232), fill="#55d6a0")
        d.ellipse((60, 85, 100, 110), fill="#a8f0d0")
    for x in (90, 146):
        d.ellipse((x, 115, x + 22, 147), fill=noir)
        d.ellipse((x + 4, 120, x + 12, 129), fill="white")
    d.arc((108, 155, 148, 190), 20, 160, fill=noir, width=5)
    return im


def bouton(parent, texte, action, couleur=CARTE, taille=10):
    return tk.Button(parent, text=texte, command=action, bg=couleur, fg=TEXTE, bd=0,
                     activebackground=ACCENT, activeforeground=TEXTE, cursor="hand2",
                     font=(POLICE, taille, "bold"), padx=14, pady=8)


def titre(parent, texte):
    tk.Label(parent, text=texte, bg=FOND, fg=TEXTE, font=(POLICE, 12, "bold")).pack(anchor="w", pady=(14, 6))


class App:
    def __init__(self, root):
        self.root = root
        root.title("Compagnon de souris")
        root.configure(bg=FOND, padx=24, pady=16)
        root.resizable(False, False)
        cfg = {"perso": "Blob", "images": [], "taille": 96, "vitesse": 15,
               "repos": "Rebondit", "clic": "Saute"}
        try:
            cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
        self.perso = cfg["perso"]
        self.fichiers = cfg["images"]
        self.v = {k: tk.IntVar(value=cfg[k]) for k in ("taille", "vitesse")}
        self.v.update({k: tk.StringVar(value=cfg[k]) for k in ("repos", "clic")})
        self.overlay = None
        self.t = 0
        self.debut_clic = None
        self.appuye = self.gauche = False
        self.interface()
        self.choisir(self.perso)
        root.protocol("WM_DELETE_WINDOW", self.quitter)
        self.animer()

    def interface(self):
        r = self.root
        self.apercu = tk.Label(r, bg=CARTE, cursor="hand2")
        self.apercu.pack(fill="x", ipady=4)
        self.apercu.bind("<Button-1>", lambda e: setattr(self, "debut_clic", self.t))
        tk.Label(r, text="Clique sur l'aperçu pour tester la réaction", bg=FOND, fg=DOUX,
                 font=(POLICE, 9)).pack()

        titre(r, "1. Choisis ton personnage")
        rang = tk.Frame(r, bg=FOND)
        rang.pack(fill="x")
        self.choix = {}
        for nom in ("Blob", "Chat", "Fantôme"):
            b = self.choix[nom] = bouton(rang, nom, lambda n=nom: self.choisir(n))
            b.pack(side="left", padx=(0, 6))
        for nom, texte, action in (("Dessin", "Dessiner", self.atelier), ("Image", "Importer", self.importer)):
            b = self.choix[nom] = bouton(rang, texte, action)
            b.pack(side="left", padx=(0, 6))

        titre(r, "2. Règle ses réactions")
        for cle, texte, options in (("repos", "Au repos", ("Immobile", "Rebondit", "Balance", "Respire")),
                                    ("clic", "Au clic", ("Saute", "Tourne", "S'écrase", "Tremble"))):
            f = tk.Frame(r, bg=FOND)
            f.pack(fill="x", pady=3)
            tk.Label(f, text=texte, width=9, anchor="w", bg=FOND, fg=DOUX, font=(POLICE, 10)).pack(side="left")
            for o in options:
                tk.Radiobutton(f, text=o, value=o, variable=self.v[cle], indicatoron=False, bd=0,
                               bg=CARTE, fg=TEXTE, selectcolor=ACCENT, activebackground=ACCENT,
                               activeforeground=TEXTE, font=(POLICE, 9), width=9, pady=5,
                               cursor="hand2").pack(side="left", padx=2)
        for cle, texte, mini, maxi in (("taille", "Taille", 48, 160), ("vitesse", "Vitesse", 4, 60)):
            f = tk.Frame(r, bg=FOND)
            f.pack(fill="x")
            tk.Label(f, text=texte, width=9, anchor="w", bg=FOND, fg=DOUX, font=(POLICE, 10)).pack(side="left")
            tk.Scale(f, from_=mini, to=maxi, orient="horizontal", variable=self.v[cle], showvalue=False,
                     bg=ACCENT, troughcolor=CARTE, bd=0, highlightthickness=0).pack(side="left", fill="x", expand=True)

        self.lancer = bouton(r, "Lancer mon compagnon", self.basculer, ACCENT, 14)
        self.lancer.pack(fill="x", pady=(18, 4))
        self.etat = tk.Label(r, bg=FOND, fg=DOUX, font=(POLICE, 9))
        self.etat.pack()

    def choisir(self, nom):
        try:
            if nom == "Image":
                self.images = [Image.open(f).convert("RGBA") for f in self.fichiers]
            elif nom == "Dessin":
                self.images = [Image.open(DESSIN).convert("RGBA")]
            else:
                self.images = [personnage(nom)]
            if not self.images:
                raise OSError
        except OSError:
            nom, self.images = "Blob", [personnage("Blob")]
        self.perso = nom
        for n, b in self.choix.items():
            b.config(bg=ACCENT if n == nom else CARTE)

    def importer(self):
        f = filedialog.askopenfilenames(title="Une image, ou plusieurs pour l'animer",
                                        filetypes=[("Images", "*.png *.gif *.jpg *.jpeg *.webp")])
        if f:
            self.fichiers = list(f)
            self.choisir("Image")

    def atelier(self):
        w = tk.Toplevel(self.root, bg=FOND, padx=16, pady=16)
        w.title("Dessine ton personnage")
        w.grab_set()
        dessin = Image.new("RGBA", (384, 384))
        d = ImageDraw.Draw(dessin)
        toile = tk.Canvas(w, width=384, height=384, bg="white", cursor="pencil", highlightthickness=0)
        toile.pack()
        etat = {"couleur": "#20223a", "avant": None}

        def tracer(e):
            x, y = etat["avant"] or (e.x, e.y)
            c = etat["couleur"]
            toile.create_line(x, y, e.x + 0.1, e.y, width=14, fill=c, capstyle="round")
            d.line((x, y, e.x, e.y), fill=c, width=14)
            d.ellipse((e.x - 7, e.y - 7, e.x + 7, e.y + 7), fill=c)
            etat["avant"] = (e.x, e.y)

        toile.bind("<Button-1>", tracer)
        toile.bind("<B1-Motion>", tracer)
        toile.bind("<ButtonRelease-1>", lambda e: etat.update(avant=None))

        def couleur():
            c = colorchooser.askcolor(parent=w)[1]
            if c:
                etat["couleur"] = c

        def effacer():
            toile.delete("all")
            d.rectangle((0, 0, 384, 384), fill=(0, 0, 0, 0))

        def garder():
            zone = dessin.getbbox()
            if not zone:
                messagebox.showinfo("Toile vide", "Dessine quelque chose d'abord.", parent=w)
                return
            dessin.crop(zone).save(DESSIN)
            w.destroy()
            self.choisir("Dessin")

        barre = tk.Frame(w, bg=FOND)
        barre.pack(pady=(12, 0))
        for texte, action in (("Couleur", couleur), ("Tout effacer", effacer), ("Utiliser ce dessin", garder)):
            bouton(barre, texte, action, ACCENT if action is garder else CARTE).pack(side="left", padx=4)

    def cadre(self, taille, fond, dur=False):
        """Image du personnage à l'instant présent."""
        im = self.images[(self.t // 150) % len(self.images)].copy()
        im.thumbnail((taille, taille))
        if self.gauche:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ox = oy = angle = 0
        sx = sy = 1.0
        onde = math.sin(self.t / 200)
        repos, clic = self.v["repos"].get(), self.v["clic"].get()
        if repos == "Rebondit":
            oy = -abs(onde) * taille * 0.08
        elif repos == "Balance":
            angle = onde * 10
        elif repos == "Respire":
            sx = sy = 1 + onde * 0.06
        if self.debut_clic is not None:
            p = (self.t - self.debut_clic) / 450
            if p >= 1:
                self.debut_clic = None
            else:
                arc = math.sin(p * math.pi)
                if clic == "Saute":
                    oy -= arc * taille * 0.4
                elif clic == "Tourne":
                    angle = p * 360
                elif clic == "S'écrase":
                    sx, sy = 1 + arc * 0.3, 1 - arc * 0.4
                else:
                    ox = math.sin(p * 40) * 8
        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))))
        if angle:
            im = im.rotate(angle, expand=True)
        masque = im.getchannel("A")
        if dur:  # bords nets sur fond transparent
            masque = masque.point(lambda a: 255 if a > 127 else 0)
        image = Image.new("RGB", (taille * 2, taille * 2), fond)
        image.paste(im, (int(taille - im.width / 2 + ox), int(taille - im.height / 2 + oy)), masque)
        return ImageTk.PhotoImage(image)

    def basculer(self):
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
            self.gauche = False
            self.lancer.config(text="Lancer mon compagnon", bg=ACCENT)
            self.etat.config(text="")
            return
        o = self.overlay = tk.Toplevel(self.root)
        o.overrideredirect(True)
        o.attributes("-topmost", True)
        if WINDOWS:
            o.attributes("-transparentcolor", CLE)
        self.vue = tk.Label(o, bg=CLE, bd=0)
        self.vue.pack()
        self.x, self.y = map(float, o.winfo_pointerxy())
        if WINDOWS:  # les clics passent à travers le personnage
            o.update_idletasks()
            u = ctypes.windll.user32
            h = u.GetParent(o.winfo_id())
            u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x80000 | 0x20)
        self.lancer.config(text="Arrêter", bg=STOP)
        self.etat.config(text="Il suit ta souris. Tu peux réduire cette fenêtre.")

    def animer(self):
        self.t += 30
        if WINDOWS and self.overlay:
            bas = bool(ctypes.windll.user32.GetAsyncKeyState(1) & 0x8000)
            if bas and not self.appuye:
                self.debut_clic = self.t
            self.appuye = bas
        self.photo = self.cadre(96, CARTE)
        self.apercu.config(image=self.photo)
        if self.overlay:
            taille = self.v["taille"].get()
            mx, my = self.overlay.winfo_pointerxy()
            k = self.v["vitesse"].get() / 100
            dx = mx + taille * 0.6 - self.x
            self.x += dx * k
            self.y += (my + taille * 0.6 - self.y) * k
            if abs(dx) > 3:
                self.gauche = dx < 0
            self.photo2 = self.cadre(taille, CLE, dur=True)
            self.vue.config(image=self.photo2)
            self.overlay.geometry(f"+{int(self.x - taille)}+{int(self.y - taille)}")
        self.root.after(30, self.animer)

    def quitter(self):
        cfg = {k: v.get() for k, v in self.v.items()}
        cfg.update(perso=self.perso, images=self.fichiers)
        try:
            CONFIG.write_text(json.dumps(cfg), encoding="utf-8")
        finally:
            self.root.destroy()


if __name__ == "__main__":
    racine = tk.Tk()
    App(racine)
    racine.mainloop()
