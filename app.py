"""Compagnon de souris - AstralIndustry"""
import json, math, random, shutil, struct, sys, tkinter as tk, wave
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageTk

RACINE = Path(__file__).resolve().parent
DOSSIERS = {n: RACINE / n for n in ("import", "animations", "sound", "hat", "dessins")}
CONFIG = RACINE / "reglages.json"
WIN = sys.platform == "win32"
if WIN:
    import ctypes, winsound
    try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception: pass

FOND, COTE, CARTE, TXT, DOUX, ACC, ROUGE, CLE = ("#0f1120", "#171a2e", "#222640",
    "#f5f6ff", "#8f95bd", "#7c5cff", "#ef5777", "#ff00fe")
F = "Segoe UI"
NOIR = "#1b1d30"
THEMES = {"Nuit": ("#0f1120", "#171a2e", "#222640", "#f5f6ff", "#8f95bd"),
          "Graphite": ("#1f1e1d", "#171615", "#302e2c", "#f3f1ea", "#a8a49b"),
          "Clair": ("#faf9f5", "#efede6", "#e4e1d8", "#24231f", "#6e6b63")}
EXT = (".png", ".gif", ".jpg", ".jpeg", ".webp")


def perso(nom, couleur):
    im = Image.new("RGBA", (256, 256)); d = ImageDraw.Draw(im)
    if nom == "Chat":
        d.polygon([(45, 125), (52, 22), (125, 75)], fill=couleur)
        d.polygon([(211, 125), (204, 22), (131, 75)], fill=couleur)
        d.ellipse((34, 60, 222, 236), fill=couleur)
        for y in (172, 192):
            d.line((18, y - 8, 78, y), fill=NOIR, width=4); d.line((178, y, 238, y - 8), fill=NOIR, width=4)
    elif nom == "Fantôme":
        d.ellipse((40, 40, 216, 210), fill=couleur); d.rectangle((40, 125, 216, 205), fill=couleur)
        for x in (40, 99, 157): d.ellipse((x, 175, x + 59, 236), fill=couleur)
    else:
        d.ellipse((28, 62, 228, 234), fill=couleur)
    for x in (88, 144):
        d.ellipse((x, 115, x + 24, 150), fill=NOIR); d.ellipse((x + 4, 120, x + 13, 130), fill="white")
    d.arc((106, 152, 150, 190), 20, 160, fill=NOIR, width=6)
    return im


def preparer():
    for p in DOSSIERS.values(): p.mkdir(exist_ok=True)
    for nom in ("Casquette", "Haut-de-forme", "Couronne"):
        f = DOSSIERS["hat"] / f"{nom}.png"
        if f.exists(): continue
        im = Image.new("RGBA", (200, 120)); d = ImageDraw.Draw(im)
        if nom == "Casquette":
            d.pieslice((35, 25, 155, 165), 180, 360, fill="#ef5777"); d.rounded_rectangle((100, 80, 195, 100), 10, fill="#c0395a")
        elif nom == "Couronne":
            d.polygon([(35, 115), (25, 20), (70, 65), (100, 5), (130, 65), (175, 20), (165, 115)], fill="#ffd23f")
        else:
            d.rectangle((55, 5, 145, 100), fill=NOIR); d.rectangle((55, 75, 145, 92), fill=ACC)
            d.rounded_rectangle((20, 95, 180, 115), 9, fill=NOIR)
        im.save(f)
    son = DOSSIERS["sound"] / "pop.wav"
    if not son.exists():
        with wave.open(str(son), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
            w.writeframes(b"".join(struct.pack("<h", int(9000 * (1 - i / 2200) * math.sin(i * (0.1 + i / 9000)))) for i in range(2200)))


def bouton(p, texte, action, fond=None, **kw):
    fond = fond or CARTE
    b = tk.Button(p, text=texte, command=action, bg=fond, fg="#ffffff" if fond in (ACC, ROUGE) else TXT, bd=0, activebackground=ACC,
                  activeforeground=TXT, cursor="hand2", font=(F, 10, "bold"), padx=14, pady=8)
    b.config(**kw)
    def entrer(e):
        b.repos = b["bg"]
        r, v, bl = (c // 256 for c in b.winfo_rgb(b.repos))
        b.config(bg="#%02x%02x%02x" % tuple(c + (255 - c) // 8 for c in (r, v, bl)))
    b.bind("<Enter>", entrer)
    b.bind("<Leave>", lambda e: b.config(bg=getattr(b, "repos", b["bg"])))
    return b


def curseur_moderne(p, mini, maxi, valeur, action):
    cv = tk.Canvas(p, width=400, height=26, bg=p["bg"], highlightthickness=0, cursor="hand2")
    def dessiner(v):
        x = 12 + 376 * (v - mini) / (maxi - mini)
        cv.delete("all")
        cv.create_line(12, 13, 388, 13, width=6, fill=CARTE, capstyle="round")
        cv.create_line(12, 13, x, 13, width=6, fill=ACC, capstyle="round")
        cv.create_oval(x - 9, 4, x + 9, 22, fill=TXT, outline=ACC, width=3)
    def bouger(e):
        v = round(mini + (maxi - mini) * min(1, max(0, (e.x - 12) / 376)))
        dessiner(v); action(v)
    cv.bind("<Button-1>", bouger); cv.bind("<B1-Motion>", bouger)
    dessiner(valeur)
    return cv


def label(p, texte, taille=10, couleur=None, **kw):
    return tk.Label(p, text=texte, bg=p["bg"], fg=couleur or DOUX, font=(F, taille, "bold" if taille > 11 else "normal"), **kw)


class App:
    def __init__(self, r):
        self.r = r
        r.title("Compagnon de souris - AstralIndustry"); r.configure(bg=FOND); r.resizable(False, False)
        cfg = dict(perso="Blob", couleur="#4fe0a8", chapeau="", taille=96, vitesse=15, repos="Rebondit",
                   clic="Saute", son="pop.wav", chap_taille=70, chap_haut=0,
                   theme="Nuit", accent="#7c5cff", opacite=94)
        try: cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError): pass
        self.c = cfg
        self.overlay = None; self.t = 0; self.clic_t = None; self.appuye = self.gauche = False
        self.ax, self.ay = 150.0, 130.0

        self.recharger(); self.construire("Personnage")
        r.protocol("WM_DELETE_WINDOW", self.quitter)
        self.animer()

    def construire(self, depart):
        global FOND, COTE, CARTE, TXT, DOUX, ACC
        FOND, COTE, CARTE, TXT, DOUX = THEMES.get(self.c["theme"], THEMES["Nuit"])
        ACC = self.c["accent"]
        r = self.r
        for w in r.winfo_children():
            if w is not self.overlay: w.destroy()
        r.configure(bg=FOND); r.attributes("-alpha", self.c["opacite"] / 100)
        if WIN:  # barre de titre assortie au thème
            r.update_idletasks()
            sombre = ctypes.c_int(self.c["theme"] != "Clair")
            try: ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.windll.user32.GetParent(r.winfo_id()), 20, ctypes.byref(sombre), 4)
            except Exception: pass
        pied = tk.Frame(r, bg=COTE); pied.pack(side="bottom", fill="x")
        label(pied, "© Droits réservés — AstralIndustry", 9).pack(pady=6)
        menu = tk.Frame(r, bg=COTE, width=180); menu.pack(side="left", fill="y")
        logo = Image.new("RGBA", (256, 256)); d = ImageDraw.Draw(logo)
        d.rounded_rectangle((0, 0, 255, 255), 60, fill=ACC)
        d.polygon([(70, 45), (70, 200), (112, 162), (140, 220), (172, 205), (145, 150), (200, 148)], fill="white")
        self.logo = ImageTk.PhotoImage(logo.resize((56, 56)))
        r.iconphoto(True, self.logo)
        tk.Label(menu, image=self.logo, bg=COTE).pack(pady=(18, 4))
        label(menu, "AstralIndustry", 12, TXT).pack(padx=24, pady=(0, 16))
        self.onglets = {}
        for n in ("Personnage", "Chapeau", "Animations", "Réglages", "Apparence"):
            icone = {"Personnage": "☺", "Chapeau": "♛", "Animations": "✦", "Réglages": "⚙", "Apparence": "◐"}[n]
            b = self.onglets[n] = bouton(menu, f"{icone}   {n}", lambda n=n: self.page(n), COTE, anchor="w", pady=11)
            b.pack(fill="x", padx=8, pady=2)

        droite = tk.Frame(r, bg=FOND); droite.pack(side="right", fill="y", padx=(0, 18), pady=18)
        label(droite, "Aperçu en direct", 12, TXT).pack(anchor="w")
        self.scene = tk.Canvas(droite, width=300, height=300, bg=CARTE, highlightthickness=0, cursor="hand2")
        self.scene.pack(pady=8)
        self.scene.bind("<Button-1>", lambda e: self.reagir())
        label(droite, "Le point = ta souris. Clique pour tester.", 9).pack()
        self.lancer = bouton(droite, "▶  START", self.basculer, ACC, font=(F, 16, "bold"), pady=12)
        self.lancer.pack(fill="x", pady=(16, 0))
        self.etat = label(droite, "●  À l'arrêt"); self.etat.pack(pady=8)

        self.centre = tk.Frame(r, bg=FOND, width=430, height=520)
        self.centre.pack(side="left", padx=18, pady=18); self.centre.pack_propagate(False)
        if self.overlay:
            self.lancer.config(text="■  STOP", bg=ROUGE); self.etat.config(text="●  Actif : il suit ta souris")
        self.page(depart)

    # ---------- images ----------
    def images_de(self, cle):
        if cle in ("Blob", "Chat", "Fantôme"): return [perso(cle, self.c["couleur"])]
        p = RACINE / cle
        sortie = []
        for f in (sorted(p.iterdir()) if p.is_dir() else [p]):
            if f.suffix.lower() in EXT:
                im = Image.open(f)
                for i in range(getattr(im, "n_frames", 1)):
                    im.seek(i); sortie.append(im.convert("RGBA"))
        return sortie

    def habiller(self, im):
        im = im.copy()
        filtre = Image.NEAREST if "pixel_" in self.c["perso"] else Image.LANCZOS
        k = 256 / max(im.size)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), filtre)
        toile = Image.new("RGBA", (512, 600))
        x, y = (512 - im.width) // 2, 250
        toile.alpha_composite(im, (x, y))
        if self.c["chapeau"]:
            try:
                h = Image.open(RACINE / self.c["chapeau"]).convert("RGBA")
                h = h.crop(h.getbbox())
                l = max(8, int(im.width * self.c["chap_taille"] / 100))
                h = h.resize((l, max(1, int(h.height * l / h.width))))
                haut = y + (im.getbbox() or (0, 0))[1]
                toile.alpha_composite(h, ((512 - l) // 2, max(0, haut - int(h.height * 0.7) - self.c["chap_haut"])))
            except (OSError, ValueError): pass
        return toile.crop(toile.getbbox() or (0, 0, 1, 1))

    def recharger(self):
        try:
            src = self.images_de(self.c["perso"])
            if not src: raise OSError
        except OSError:
            self.c["perso"] = "Blob"; src = self.images_de("Blob")
        self.images = [self.habiller(i) for i in src]

    def regler(self, cle, val):
        self.c[cle] = val; self.recharger()
        if cle == "opacite": self.r.attributes("-alpha", val / 100)

    # ---------- pages ----------
    def page(self, nom):
        self.nom_page = nom
        for n, b in self.onglets.items():
            b.repos = ACC if n == nom else COTE; b.config(bg=b.repos, fg="#ffffff" if n == nom else TXT)
        for w in self.centre.winfo_children(): w.destroy()
        label(self.centre, nom, 20, TXT).pack(anchor="w")
        aide = {"Personnage": "Choisis, dessine ou importe ton compagnon.",
                "Chapeau": "Ajoute une touche personnelle.",
                "Animations": "Décide comment il réagit.",
                "Réglages": "Ajuste sa taille et sa vitesse.",
                "Apparence": "Personnalise ton menu."}[nom]
        label(self.centre, aide).pack(anchor="w")
        tk.Frame(self.centre, bg=ACC, height=3, width=48).pack(anchor="w", pady=(6, 8))
        getattr(self, "p_" + nom.lower().replace("é", "e"))(self.centre)

    def rangee(self, p):
        f = tk.Frame(p, bg=FOND); f.pack(anchor="w", pady=6); return f

    def grille(self, p, elements, choisi, action, hauteur):
        zone = tk.Frame(p, bg=FOND); zone.pack(fill="x", pady=6)
        cv = tk.Canvas(zone, bg=FOND, height=hauteur, width=405, highlightthickness=0)
        st = ttk.Style(); st.theme_use("clam")
        st.configure("Vertical.TScrollbar", background=CARTE, troughcolor=FOND, bordercolor=FOND,
                     arrowcolor=DOUX, lightcolor=CARTE, darkcolor=CARTE)
        sb = ttk.Scrollbar(zone, command=cv.yview); cv.config(yscrollcommand=sb.set)
        cv.pack(side="left"); sb.pack(side="right", fill="y")
        f = tk.Frame(cv, bg=FOND); cv.create_window(0, 0, window=f, anchor="nw")
        f.bind("<Configure>", lambda e: cv.config(scrollregion=cv.bbox("all")))
        cv.bind_all("<MouseWheel>", lambda e: cv.winfo_exists() and cv.yview_scroll(-e.delta // 120, "units"))
        self.vignettes = getattr(self, "vignettes", [])[-60:]
        for i, (cle, nom) in enumerate(elements):
            try: im = self.images_de(cle)[0] if cle else Image.new("RGBA", (64, 64))
            except (OSError, IndexError): continue
            im.thumbnail((64, 64))
            ph = ImageTk.PhotoImage(im); self.vignettes.append(ph)
            def clic(c=cle): action(c); self.page(self.nom_page)
            bouton(f, nom[:12], clic, ACC if cle == choisi else CARTE, image=ph, compound="top",
                   width=100, height=100, padx=4, font=(F, 9)).grid(row=i // 3, column=i % 3, padx=5, pady=5)

    def fichiers(self, dossier):
        return [(f.relative_to(RACINE).as_posix(), f.stem) for f in sorted(DOSSIERS[dossier].iterdir())
                if f.is_dir() or f.suffix.lower() in EXT]

    def p_personnage(self, p):
        liste = [(n, n) for n in ("Blob", "Chat", "Fantôme")] + self.fichiers("dessins") + self.fichiers("import") + self.fichiers("animations")
        self.grille(p, liste, self.c["perso"], lambda c: self.regler("perso", c), 300)
        f = self.rangee(p)
        bouton(f, "Dessin normal", lambda: self.atelier(False)).pack(side="left", padx=(0, 6))
        bouton(f, "Dessin pixel", lambda: self.atelier(True)).pack(side="left", padx=(0, 6))
        bouton(f, "Importer", lambda: self.importer("import")).pack(side="left")
        label(p, "Couleur (Blob, Chat, Fantôme)").pack(anchor="w")
        f = self.rangee(p)
        for col in ("#4fe0a8", "#ffa94d", "#e8eaff", "#ff7eb6", "#5ab8ff", "#ffd23f"):
            bouton(f, "  ", lambda c=col: self.regler("couleur", c), col).pack(side="left", padx=3)
        def libre():
            c = colorchooser.askcolor()[1]
            if c: self.regler("couleur", c)
        bouton(f, "+", libre).pack(side="left", padx=3)

    def p_chapeau(self, p):
        self.grille(p, [("", "Aucun")] + self.fichiers("hat"), self.c["chapeau"], lambda c: self.regler("chapeau", c), 230)
        bouton(p, "Importer un chapeau (PNG)", lambda: self.importer("hat")).pack(anchor="w")
        self.curseur(p, "Taille du chapeau", "chap_taille", 30, 150)
        self.curseur(p, "Hauteur du chapeau", "chap_haut", -100, 60)

    def p_animations(self, p):
        for cle, titre, options in (("repos", "Au repos", ("Immobile", "Rebondit", "Balance", "Respire")),
                                    ("clic", "Au clic", ("Saute", "Tourne", "S'écrase", "Tremble"))):
            label(p, titre, 12, TXT).pack(anchor="w", pady=(14, 0))
            f = self.rangee(p)
            for o in options:
                bouton(f, o, lambda c=cle, o=o: (self.c.update({c: o}), self.reagir(), self.page("Animations")),
                       ACC if self.c[cle] == o else CARTE, width=7, padx=6).pack(side="left", padx=3)
        label(p, "Son au clic", 12, TXT).pack(anchor="w", pady=(14, 0))
        f = self.rangee(p)
        for s in [""] + [x.name for x in sorted(DOSSIERS["sound"].glob("*.wav"))][:3]:
            bouton(f, s[:-4] or "Aucun", lambda s=s: (self.c.update(son=s), self.reagir(), self.page("Animations")),
                   ACC if self.c["son"] == s else CARTE).pack(side="left", padx=3)
        bouton(f, "+ .wav", lambda: self.importer("sound")).pack(side="left", padx=3)
        label(p, "Animation image par image : mets un GIF, ou un dossier\nd'images, dans « animations ».", justify="left").pack(anchor="w", pady=16)

    def p_reglages(self, p):
        self.curseur(p, "Taille", "taille", 48, 180)
        self.curseur(p, "Vitesse de suivi", "vitesse", 3, 60)
        label(p, "Vos fichiers sont rangés ici :\n" + str(RACINE), wraplength=400, justify="left").pack(anchor="w", pady=24)

    def p_apparence(self, p):
        def changer(cle, val):
            self.c[cle] = val; self.construire("Apparence")
        label(p, "Thème", 12, TXT).pack(anchor="w", pady=(10, 0))
        f = self.rangee(p)
        for n in THEMES:
            bouton(f, n, lambda n=n: changer("theme", n), ACC if self.c["theme"] == n else CARTE, width=9).pack(side="left", padx=(0, 6))
        label(p, "Couleur principale", 12, TXT).pack(anchor="w", pady=(14, 0))
        f = self.rangee(p)
        for col in ("#7c5cff", "#2f80ed", "#00a884", "#d97757", "#e0457b"):
            bouton(f, "✓" if self.c["accent"] == col else "  ", lambda c=col: changer("accent", c), col, width=2).pack(side="left", padx=(0, 6))
        def libre():
            c = colorchooser.askcolor()[1]
            if c: changer("accent", c)
        bouton(f, "+", libre).pack(side="left")
        self.curseur(p, "Opacité du menu (%)", "opacite", 60, 100)

    def curseur(self, p, titre, cle, mini, maxi):
        l = label(p, f"{titre} : {self.c[cle]}", 12, TXT); l.pack(anchor="w", pady=(16, 4))
        def change(v):
            if int(v) != self.c[cle]:
                self.regler(cle, int(v)); l.config(text=f"{titre} : {v}")
        curseur_moderne(p, mini, maxi, self.c[cle], change).pack(anchor="w")

    def importer(self, dossier):
        types = [("Son WAV", "*.wav")] if dossier == "sound" else [("Images", "*.png *.gif *.jpg *.jpeg *.webp")]
        for f in filedialog.askopenfilenames(filetypes=types):
            dest = DOSSIERS[dossier] / Path(f).name
            if Path(f).resolve() != dest.resolve(): shutil.copy2(f, dest)
            cle = dest.relative_to(RACINE).as_posix()
            if dossier == "import": self.regler("perso", cle)
            elif dossier == "hat": self.regler("chapeau", cle)
            else: self.c["son"] = dest.name
        self.page(self.nom_page)

    def atelier(self, pixel):
        w = tk.Toplevel(self.r, bg=FOND, padx=16, pady=16); w.title("Dessin pixel" if pixel else "Dessin normal"); w.grab_set()
        n = 32 if pixel else 384
        k = 384 // n
        img = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(img)
        cv = tk.Canvas(w, width=384, height=384, bg="white", highlightthickness=0, cursor="pencil"); cv.pack()
        e_ = {"col": NOIR, "avant": None}
        ep = tk.IntVar(value=1 if pixel else 14)

        def vue():
            e_["photo"] = ImageTk.PhotoImage(img.resize((384, 384), Image.NEAREST))
            cv.delete("all"); cv.create_image(0, 0, image=e_["photo"], anchor="nw")
            if pixel:
                for i in range(0, 385, k):
                    cv.create_line(i, 0, i, 384, fill="#ddd"); cv.create_line(0, i, 384, i, fill="#ddd")

        def tracer(e):
            x, y = e.x // k, e.y // k
            a = e_["avant"] or (x, y)
            t = ep.get(); col = e_["col"] or (0, 0, 0, 0)
            d.line((*a, x, y), fill=col, width=t)
            if t > 1: d.ellipse((x - t // 2, y - t // 2, x + t // 2, y + t // 2), fill=col)
            e_["avant"] = (x, y); vue()

        cv.bind("<Button-1>", tracer); cv.bind("<B1-Motion>", tracer)
        cv.bind("<ButtonRelease-1>", lambda e: e_.update(avant=None))

        def couleur():
            c = colorchooser.askcolor(parent=w)[1]
            if c: e_["col"] = c

        def garder():
            if not img.getbbox(): return messagebox.showinfo("Vide", "Dessine d'abord.", parent=w)
            prefixe = "pixel_" if pixel else "dessin_"
            i = 1
            while (DOSSIERS["dessins"] / f"{prefixe}{i}.png").exists(): i += 1
            f = DOSSIERS["dessins"] / f"{prefixe}{i}.png"
            img.crop(img.getbbox()).save(f); w.destroy()
            self.regler("perso", f.relative_to(RACINE).as_posix()); self.page("Personnage")

        b = tk.Frame(w, bg=FOND); b.pack(pady=(10, 0))
        tk.Scale(b, from_=1, to=4 if pixel else 40, variable=ep, orient="horizontal", bg=FOND, fg=TXT, highlightthickness=0).pack(side="left")
        for t, a in (("Couleur", couleur), ("Gomme", lambda: e_.update(col=None)),
                     ("Effacer", lambda: (d.rectangle((0, 0, n, n), fill=(0, 0, 0, 0)), vue())), ("Enregistrer", garder)):
            bouton(b, t, a, ACC if a is garder else CARTE, padx=8).pack(side="left", padx=3)
        vue()

    # ---------- animation ----------
    def reagir(self):
        self.clic_t = self.t
        son = DOSSIERS["sound"] / self.c["son"]
        if WIN and self.c["son"] and son.exists():
            winsound.PlaySound(str(son), winsound.SND_FILENAME | winsound.SND_ASYNC)

    def cadre(self, taille, gauche):
        im = self.images[(self.t // 150) % len(self.images)].copy()
        im.thumbnail((taille, int(taille * 1.3)))
        if gauche: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ox = oy = angle = 0; sx = sy = 1.0
        onde = math.sin(self.t / 200)
        repos = self.c["repos"]
        if repos == "Rebondit": oy = -abs(onde) * taille * 0.08
        elif repos == "Balance": angle = onde * 10
        elif repos == "Respire": sx = sy = 1 + onde * 0.06
        if self.clic_t is not None and self.t - self.clic_t < 450:
            p = (self.t - self.clic_t) / 450; arc = math.sin(p * math.pi)
            clic = self.c["clic"]
            if clic == "Saute": oy -= arc * taille * 0.4
            elif clic == "Tourne": angle = p * 360
            elif clic == "S'écrase": sx, sy = 1 + arc * 0.3, 1 - arc * 0.4
            else: ox = math.sin(p * 40) * 8
        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))))
        if angle: im = im.rotate(angle, expand=True)
        cote = int(taille * 2.4)
        fond = Image.new("RGBA", (cote, cote))
        fond.paste(im, (int((cote - im.width) / 2 + ox), int((cote - im.height) / 2 + oy)))
        return fond

    def basculer(self):
        if self.overlay:
            self.overlay.destroy(); self.overlay = None
            self.lancer.config(text="▶  START", bg=ACC); self.lancer.repos = ACC
            self.etat.config(text="●  À l'arrêt", fg=DOUX); return
        o = self.overlay = tk.Toplevel(self.r)
        o.overrideredirect(True); o.attributes("-topmost", True)
        if WIN: o.attributes("-transparentcolor", CLE)
        self.vue = tk.Label(o, bg=CLE, bd=0); self.vue.pack()
        self.x, self.y = map(float, o.winfo_pointerxy())
        if WIN:
            o.update_idletasks(); u = ctypes.windll.user32; h = u.GetParent(o.winfo_id())
            u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x80000 | 0x20)
        self.lancer.config(text="■  STOP", bg=ROUGE); self.lancer.repos = ROUGE
        self.etat.config(text="●  Actif : il suit ta souris", fg="#4fe0a8")

    def animer(self):
        self.t += 30
        k = self.c["vitesse"] / 100
        # aperçu : le personnage suit un point qui se déplace
        px, py = 150 + 100 * math.cos(self.t / 900), 160 + 60 * math.sin(self.t / 600)
        dx = px - self.ax; self.ax += dx * k; self.ay += (py - self.ay) * k
        self.apercu = ImageTk.PhotoImage(self.cadre(self.c["taille"], dx < 0))
        self.scene.delete("all")
        self.scene.create_image(self.ax, self.ay, image=self.apercu)
        self.scene.create_oval(px - 5, py - 5, px + 5, py + 5, fill=TXT, outline=ACC, width=3)
        if self.overlay:
            if WIN:
                bas = bool(ctypes.windll.user32.GetAsyncKeyState(1) & 0x8000)
                if bas and not self.appuye: self.reagir()
                self.appuye = bas
            t = self.c["taille"]
            mx, my = self.overlay.winfo_pointerxy()
            dx = mx + t * 0.7 - self.x; self.x += dx * k; self.y += (my + t * 0.7 - self.y) * k
            if abs(dx) > 3: self.gauche = dx < 0
            im = self.cadre(t, self.gauche)
            dur = Image.new("RGB", im.size, CLE)
            dur.paste(im, (0, 0), im.getchannel("A").point(lambda a: 255 if a > 127 else 0))
            self.photo = ImageTk.PhotoImage(dur); self.vue.config(image=self.photo)
            self.overlay.geometry(f"+{int(self.x - im.width / 2)}+{int(self.y - im.height / 2)}")
        self.r.after(30, self.animer)

    def quitter(self):
        try: CONFIG.write_text(json.dumps(self.c), encoding="utf-8")
        finally: self.r.destroy()


if __name__ == "__main__":
    preparer()
    racine = tk.Tk()
    App(racine)
    racine.mainloop()
