"""Compagnon de souris - AstralIndustry"""
import base64, io, json, math, os, queue, secrets, struct, subprocess, sys, threading, time, wave, webbrowser
import tkinter as tk
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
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


HTML = """<!doctype html><html lang=fr><meta charset=utf-8><title>Compagnon de souris</title><style>
:root{--a:#7c5cff}*{box-sizing:border-box;margin:0;padding:0;font-family:'Segoe UI',system-ui}
body{height:100vh;overflow:hidden;display:grid;grid-template-columns:180px minmax(0,1fr) 300px;color:#eef;background:radial-gradient(circle at 70% 0,#2a2160,#0c0e1a 60%)}
nav,aside{background:#ffffff08;padding:16px 12px;display:flex;flex-direction:column;gap:6px;min-height:0}nav h2{font-size:17px;margin:0 6px 12px}
main{padding:16px;overflow:auto}#page{max-width:820px;margin:0 auto;display:flex;flex-direction:column;gap:12px}
.card{background:#ffffff0b;border:1px solid #ffffff12;border-radius:16px;padding:14px}h1{font-size:21px}h3{margin-bottom:9px;font-size:12px;color:#a6acd6;text-transform:uppercase}
button,.btn{border:1px solid #ffffff14;background:#ffffff0d;color:#eef;border-radius:10px;padding:9px 14px;cursor:pointer;font-size:14px;transition:background .15s}
button:hover,.btn:hover{background:#ffffff22}.on{background:var(--a)!important;border-color:var(--a)}
nav button{text-align:left}.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:8px}
.grid button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;min-height:100px;padding:8px;font-size:12px;overflow:hidden}.grid img{width:56px;height:56px;object-fit:contain}
input[type=range]{width:100%;accent-color:var(--a)}input[type=color]{width:44px;height:36px;border:0;background:none;cursor:pointer}
#vue{width:100%;aspect-ratio:1;border-radius:16px;background:#0007;cursor:pointer}
#go{margin-top:8px;padding:14px;font-size:17px;font-weight:700;background:var(--a)}footer{margin-top:auto;font-size:11px;color:#777ca5;text-align:center}
canvas{background:#fff;border-radius:12px;width:320px;height:320px;image-rendering:pixelated;cursor:crosshair;touch-action:none;display:block;margin:10px auto}
@media(max-width:860px){body{grid-template-columns:130px minmax(0,1fr) 220px}}
</style><nav><h2>AstralIndustry</h2></nav><main></main><aside><img id=vue><button id=go></button><footer>© Droits réservés — AstralIndustry</footer></aside>
<script>
const $=s=>document.querySelector(s),base=location.pathname;let E,page='Personnage',pixel=false,encre='#1b1d30';
const api=async(a,d={})=>{E=await(await fetch(base+a,{method:'POST',body:JSON.stringify(d)})).json();dessiner()};
function el(tag,parent,props={}){const e=Object.assign(document.createElement(tag),props);parent.append(e);return e}
const set=(k,v)=>api('regler',{k,v});
function choix(p,liste,k){const r=el('div',p,{className:'row'});for(const[v,n]of liste)el('button',r,{textContent:n,className:E.c[k]===v?'on':'',onclick:()=>set(k,v)})}
function tuiles(p,liste,k){const g=el('div',p,{className:'grid'});for(const o of liste){const b=el('button',g,{className:E.c[k]===o.cle?'on':'',onclick:()=>set(k,o.cle)});if(o.img)el('img',b,{src:o.img});el('span',b,{textContent:o.nom})}}
function fichier(p,texte,dossier,accept){const l=el('label',p,{className:'btn',textContent:texte});el('input',l,{type:'file',accept,hidden:true,onchange:e=>{const f=e.target.files[0],r=new FileReader();r.onload=()=>api('importer',{dossier,nom:f.name,data:r.result});r.readAsDataURL(f)}})}
function glisse(p,t,k,min,max){const h=el('h3',p,{textContent:t+' : '+E.c[k]});let m;el('input',p,{type:'range',min,max,value:E.c[k],oninput:e=>{const v=+e.target.value;h.textContent=t+' : '+v;clearTimeout(m);m=setTimeout(()=>fetch(base+'regler',{method:'POST',body:JSON.stringify({k,v})}),80);E.c[k]=v}})}
let toile;
function atelier(){const p=document.createElement('div');p.className='card';let gomme=false,a,n=32;
const r=el('div',p,{className:'row'}),c=el('canvas',p),x=c.getContext('2d');
const mode=(v,b)=>{pixel=v;n=v?32:320;c.width=c.height=n;[...r.querySelectorAll('.m')].forEach(o=>o.classList.toggle('on',o===b))};
for(const[v,t]of[[false,'Normal'],[true,'Pixel']]){const b=el('button',r,{textContent:t,className:'m',onclick:()=>mode(v,b)})}
el('input',r,{type:'color',value:encre,oninput:e=>encre=e.target.value});
el('button',r,{textContent:'Gomme',onclick:e=>{gomme=!gomme;e.target.classList.toggle('on',gomme)}});
el('button',r,{textContent:'Effacer',onclick:()=>x.clearRect(0,0,n,n)});
const trait=e=>{if(!(e.buttons&1))return a=null;const k=n/c.clientWidth,px=Math.floor(e.offsetX*k),py=Math.floor(e.offsetY*k);x.globalCompositeOperation=gomme?'destination-out':'source-over';x.fillStyle=x.strokeStyle=encre;
if(pixel)x.fillRect(px,py,1,1);else{x.lineWidth=12;x.lineCap='round';x.beginPath();x.moveTo(...(a||[px,py]));x.lineTo(px+.1,py);x.stroke()}a=[px,py]};
c.onpointerdown=c.onpointermove=trait;c.onpointerup=c.onpointerleave=()=>a=null;
el('button',el('div',p,{className:'row'}),{textContent:'Utiliser ce dessin',className:'on',onclick:()=>{if(!x.getImageData(0,0,n,n).data.some(v=>v))return;page='Personnage';api('importer',{dossier:'dessins',nom:pixel?'pixel_':'dessin_',data:c.toDataURL()})}});
mode(false,r.querySelector('.m'));return p}
function carte(p,t){const c=el('div',p,{className:'card'});el('h3',c,{textContent:t});return c}
let vue='';
function dessiner(){const nav=$('nav'),m=$('main'),haut=vue===page?m.scrollTop:0;vue=page;nav.querySelectorAll('button').forEach(b=>b.remove());
for(const n of['Personnage','Dessin','Chapeau','Réglages'])el('button',nav,{textContent:n,className:n===page?'on':'',onclick:()=>{page=n;dessiner()}});
m.textContent='';const p=el('div',m,{id:'page'});el('h1',p,{textContent:page});document.documentElement.style.setProperty('--a',E.c.accent);
$('#go').textContent=E.actif?'■  STOP':'▶  START';
if(page==='Personnage'){tuiles(carte(p,'Ta collection'),E.persos,'perso');const r=el('div',carte(p,'Couleur et import'),{className:'row'});el('input',r,{type:'color',value:E.c.couleur,onchange:e=>set('couleur',e.target.value)});fichier(r,'Importer une image','import','image/*')}
if(page==='Dessin')p.append(toile||(toile=atelier()));
if(page==='Chapeau'){const c=carte(p,'Choisis un chapeau');tuiles(c,E.chapeaux,'chapeau');const d=carte(p,'Ajustement');glisse(d,'Taille','chap_taille',30,150);glisse(d,'Hauteur','chap_haut',-100,60);fichier(el('div',d,{className:'row'}),'Importer un PNG','hat','.png')}
if(page==='Réglages'){const t=carte(p,'Mouvement');glisse(t,'Taille','taille',48,180);glisse(t,'Vitesse de suivi','vitesse',3,60);
choix(carte(p,'Au repos'),['Immobile','Rebondit','Balance','Respire'].map(v=>[v,v]),'repos');choix(carte(p,'Au clic'),['Saute','Tourne',"S'écrase",'Tremble'].map(v=>[v,v]),'clic');
const son=carte(p,'Son au clic');choix(son,[['','Aucun'],...E.sons.map(v=>[v,v])],'son');fichier(el('div',son,{className:'row'}),'Importer un .wav','sound','.wav');
el('input',carte(p,'Couleur du menu'),{type:'color',value:E.c.accent,onchange:e=>set('accent',e.target.value)})}
m.scrollTop=haut}
$('#go').onclick=()=>api('basculer');$('#vue').onclick=()=>api('reagir');
const image=()=>$('#vue').src=base+'apercu?'+Date.now();$('#vue').onload=$('#vue').onerror=()=>setTimeout(image,60);image();
onpagehide=()=>navigator.sendBeacon(base+'fermer','{}');api('etat');
</script></html>"""

class App:
    def __init__(self, r):
        self.r = r
        self.c = dict(perso="Blob", couleur="#4fe0a8", chapeau="", taille=96, vitesse=15, repos="Rebondit",
                      clic="Saute", son="pop.wav", chap_taille=70, chap_haut=0, accent="#7c5cff")
        try: self.c.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError): pass
        self.overlay = None; self.t = 0; self.clic_t = None; self.appuye = self.gauche = False
        self.ax, self.ay = 150.0, 150.0
        self.file = queue.Queue(); self.vu = time.time(); self.fin = None
        self.recharger(); self.animer()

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

    def uri(self, cle):
        try:
            im = self.images_de(cle)[0]; im.thumbnail((96, 96)); b = io.BytesIO(); im.save(b, "PNG")
            return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
        except (OSError, IndexError): return ""

    def liste(self, *dossiers):
        return [f.relative_to(RACINE).as_posix() for d in dossiers for f in sorted(DOSSIERS[d].iterdir())
                if f.is_dir() or f.suffix.lower() in EXT]

    def etat(self):
        o = lambda cle: {"cle": cle, "nom": Path(cle).stem[:14], "img": self.uri(cle)}
        return {"c": self.c, "actif": bool(self.overlay),
                "persos": [o(c) for c in ["Blob", "Chat", "Fantôme"] + self.liste("dessins", "import", "animations")],
                "chapeaux": [{"cle": "", "nom": "Aucun", "img": ""}] + [o(c) for c in self.liste("hat")],
                "sons": sorted(f.name for f in DOSSIERS["sound"].glob("*.wav"))}

    def action(self, nom, d):
        if nom == "regler" and d["k"] in self.c:
            self.c[d["k"]] = d["v"]; self.recharger()
            if d["k"] in ("son", "clic"): self.reagir()
            CONFIG.write_text(json.dumps(self.c), encoding="utf-8")
        elif nom == "importer" and d["dossier"] in DOSSIERS:
            dossier, fichier = DOSSIERS[d["dossier"]], Path(d["nom"]).name
            if d["dossier"] == "dessins":
                fichier = f"{'pixel' if 'pixel' in fichier else 'dessin'}_{int(time.time())}.png"
            if Path(fichier).suffix.lower() in EXT + (".wav",):
                (dossier / fichier).write_bytes(base64.b64decode(d["data"].split(",", 1)[1]))
                cle = (dossier / fichier).relative_to(RACINE).as_posix()
                k = {"hat": "chapeau", "sound": "son"}.get(d["dossier"], "perso")
                self.action("regler", {"k": k, "v": fichier if k == "son" else cle})
        elif nom == "basculer": self.basculer()
        elif nom == "reagir": self.reagir()
        return self.etat()

    def apercu(self):
        k = self.c["vitesse"] / 100
        px, py = 150 + 95 * math.cos(self.t / 900), 165 + 55 * math.sin(self.t / 600)
        dx = px - self.ax; self.ax += dx * min(1, k * 2); self.ay += (py - self.ay) * min(1, k * 2)
        scene = Image.new("RGBA", (300, 300))
        im = self.cadre(self.c["taille"], dx < 0)
        scene.paste(im, (int(self.ax - im.width / 2), int(self.ay - im.height / 2)), im)
        ImageDraw.Draw(scene).ellipse((px - 6, py - 6, px + 6, py + 6), fill="white")
        b = io.BytesIO(); scene.save(b, "PNG", compress_level=1); return b.getvalue()

    def basculer(self):
        if self.overlay:
            self.overlay.destroy(); self.overlay = None; return
        o = self.overlay = tk.Toplevel(self.r)
        o.overrideredirect(True); o.attributes("-topmost", True)
        if WIN: o.attributes("-transparentcolor", CLE)
        self.vue = tk.Label(o, bg=CLE, bd=0); self.vue.pack()
        self.x, self.y = map(float, o.winfo_pointerxy())
        if WIN:
            o.update_idletasks(); u = ctypes.windll.user32; h = u.GetParent(o.winfo_id())
            u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x80000 | 0x20)

    def animer(self):
        self.t += 30
        k = self.c["vitesse"] / 100
        while not self.file.empty():
            fn, boite, fait = self.file.get()
            try: boite.append(fn())
            except Exception as e: boite.append(e)
            fait.set()
        maintenant = time.time()
        if (self.fin and maintenant > self.fin) or maintenant - self.vu > 150:
            self.r.destroy(); return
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

def lancer():
    preparer()
    racine = tk.Tk(); racine.withdraw()
    app = App(racine)
    base = f"/{secrets.token_urlsafe(16)}/"

    def principal(fn):
        boite, fait = [], threading.Event()
        app.file.put((fn, boite, fait)); fait.wait(10)
        if not boite or isinstance(boite[0], Exception): raise RuntimeError(boite)
        return boite[0]

    class Web(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def envoyer(self, data, type_):
            self.send_response(200); self.send_header("Content-Type", type_)
            self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(data)

        def do_GET(self):
            if not self.path.startswith(base): return self.send_error(404)
            app.vu, app.fin = time.time(), None
            if self.path[len(base):].startswith("apercu"):
                self.envoyer(principal(app.apercu), "image/png")
            else: self.envoyer(HTML.encode(), "text/html; charset=utf-8")

        def do_POST(self):
            if not self.path.startswith(base): return self.send_error(404)
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
            nom = self.path[len(base):]
            if nom == "fermer":
                app.fin = time.time() + 3; return self.envoyer(b"{}", "application/json")
            app.vu, app.fin = time.time(), None
            self.envoyer(json.dumps(principal(lambda: app.action(nom, d))).encode(), "application/json")

    s = ThreadingHTTPServer(("127.0.0.1", 0), Web)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{s.server_port}{base}"
    edges = [Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe" for v in ("ProgramFiles(x86)", "ProgramFiles")]
    edge = next((e for e in edges if e.is_file()), None)
    if edge: subprocess.Popen([str(edge), f"--app={url}", "--window-size=1020,700"])
    else: webbrowser.open(url)
    racine.mainloop()


if __name__ == "__main__":
    lancer()
