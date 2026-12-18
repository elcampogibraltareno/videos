"""Monta un reel vertical (1080x1920, 30 fps) a partir de una ficha JSON.

Uso:
  python3 sistema/reel.py piezas/AAAA-MM-DD/reel.json --stills   # fotogramas clave para revisar
  python3 sistema/reel.py piezas/AAAA-MM-DD/reel.json            # vídeo final con voz y música

Ficha:
{
 "id": "2026-12-06-planes-puente",
 "audio": "audio/<id del guion>",          # mp3 por frase (generados por voz.yml)
 "pausas": [0.15, 0.35, ...],              # opcional: pausa tras cada frase
 "musica": "medios/<pedido>/tema.mp3", "musica_desde": 30, "musica_vol": 0.7,
 "escenas": [
   {"tipo": "gancho", "foto": "medios/.../x.jpg", "foco": 0.55, "desde_frase": 0,
    "cajas": ["ESTO NO ES", "EL CARIBE"], "pastilla": "ESTÁ EN EL CAMPO DE GIBRALTAR", "pastilla_frase": 1},
   {"tipo": "lugar", "foto": "...", "desde_frase": 2, "num": "1", "titulo": "Duna de Bolonia", "sub": "Más de 30 metros de arena · Tarifa"},
   {"tipo": "dato", "video": "medios/.../clip.mp4", "desde_frase": 3, "cifra": "14 KM", "texto": "hasta África"},
   {"tipo": "texto", "foto": "...", "desde_frase": 4, "titulo": "Una frase corta", "sub": "opcional"},
   {"tipo": "cierre", "fotos": ["...", "..."], "desde_frase": 7, "titulo": "5 PLANES",
    "sub": ["para el puente", "sin salir del Campo"], "pastilla": "GUÁRDALO", "pastilla_frase": 8}
 ]
}
"""
import sys, os, io, json, glob, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import line, block, pill, boxed, chrome, ancho, partir, G, S, T, K, W, GD
import cairosvg
from PIL import Image
import numpy as np

Wd, Hd, FPS, XF = 1080, 1920, 30, 0.3
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def R(p): return p if os.path.isabs(p) else os.path.join(REPO, p)


def sh(*a, **k): return subprocess.run(list(a), check=True, **k)


def dur_of(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def el(svg, t_in, t, dy=40, d=0.4):
    k = ease((t - t_in) / d)
    return "" if k <= 0 else f'<g opacity="{k:.3f}" transform="translate(0,{(1-k)*dy:.1f})">{svg}</g>'


def fit(font, text, size, maxw=912, track=0):
    while ancho(font, text, size, track) > maxw and size > 20: size -= 2
    return size


# ---------------- voz ----------------
def preparar_voz(spec, tmp):
    fs = sorted(glob.glob(R(spec["audio"]) + "/*.mp3"))
    if not fs: raise SystemExit("No hay audio en " + spec["audio"])
    n = len(fs); pausas = spec.get("pausas") or [0.3] * (n - 1) + [0.9]
    t = 0.25; P = []; parts = []
    for i, f in enumerate(fs):
        c = f"{tmp}/c{i}.wav"; p = f"{tmp}/p{i}.wav"
        sh("ffmpeg", "-loglevel", "error", "-y", "-i", f, "-af",
           "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,aresample=44100",
           "-ac", "1", c)
        d = dur_of(c)
        sh("ffmpeg", "-loglevel", "error", "-y", "-i", c, "-af", f"afade=t=out:st={d-0.1:.3f}:d=0.1,apad=pad_dur={pausas[i]}", p)
        P.append((t, d)); t += d + pausas[i]; parts.append(p)
    sh("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.25", f"{tmp}/sil.wav")
    open(f"{tmp}/l.txt", "w").write(f"file '{tmp}/sil.wav'\n" + "".join(f"file '{x}'\n" for x in parts))
    sh("ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-af",
       "highpass=f=70,equalizer=f=160:t=q:w=1:g=2,equalizer=f=7000:t=q:w=2:g=-2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,loudnorm=I=-16:TP=-1.5",
       "-ar", "44100", f"{tmp}/voz.wav")
    return P, dur_of(f"{tmp}/voz.wav")


# ---------------- fondos ----------------
class Foto:
    def __init__(self, path, foco=0.5, zin=True, pan=0.0):
        im = Image.open(R(path)).convert("RGB"); w, h = im.size
        if w / h > 9 / 16:
            cw = h * 9 / 16; x0 = max(0, min(w - cw, foco * w - cw / 2)); im = im.crop((int(x0), 0, int(x0 + cw), h))
        else:
            ch = w * 16 / 9; y0 = (h - ch) / 2; im = im.crop((0, int(y0), w, int(y0 + ch)))
        if im.width < 700: print("AVISO: foto de poca resolución", path, im.size)
        self.im = im.resize((int(Wd * 1.18), int(Hd * 1.18)), Image.LANCZOS); self.zin = zin; self.pan = pan

    def at(self, k):
        k = max(0.0, min(1.0, k)); k = k * k * (3 - 2 * k) * 0.35 + k * 0.65
        z = 1 + 0.14 * k if self.zin else 1.14 - 0.14 * k
        im = self.im; w2, h2 = im.width / z, im.height / z
        cx = im.width / 2 + self.pan * (k - 0.5) * (im.width - w2); cy = im.height / 2
        x0 = min(max(0.0, cx - w2 / 2), im.width - w2); y0 = min(max(0.0, cy - h2 / 2), im.height - h2)
        return im.resize((Wd, Hd), Image.BILINEAR, box=(max(0.0, x0), max(0.0, y0), min(im.width, x0 + w2), min(im.height, y0 + h2)))


class Serie:
    """Varias fotos dentro de una misma escena, con fundidos cortos: más ritmo, sin pantallas muertas."""
    def __init__(self, paths, focos, i0):
        self.f = [Foto(p, fc, (i0 + j) % 2 == 0, (-1) ** (i0 + j) * 0.6) for j, (p, fc) in enumerate(zip(paths, focos))]

    def at(self, k):
        n = len(self.f); x = max(0.0, min(0.9999, k)) * n; j = int(x); kk = x - j
        a = self.f[j].at(kk)
        xf = 0.12
        if kk > 1 - xf and j < n - 1:
            return Image.blend(a, self.f[j + 1].at(0.0), ease((kk - (1 - xf)) / xf))
        return a


class Video:
    def __init__(self, path, foco=0.5, desde=0.0, dur=10.0):
        w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                                 "stream=width,height", "-of", "csv=p=0", R(path)]).decode().strip().split(",")[:2])
        if w / h > 9 / 16:
            sc_h = Hd; sc_w = int(w * Hd / h) // 2 * 2; x = int(max(0, min(sc_w - Wd, foco * sc_w - Wd / 2))); crop = f"scale={sc_w}:{sc_h},crop={Wd}:{Hd}:{x}:0"
        else:
            crop = f"scale={Wd}:-2,crop={Wd}:{Hd}"
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(desde), "-i", R(path), "-t", str(dur + 1),
                                   "-vf", f"fps={FPS},{crop},format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.n = -1; self.last = Image.new("RGB", (Wd, Hd), GD)

    def at_frame(self, idx):
        while self.n < idx:
            b = self.p.stdout.read(Wd * Hd * 3)
            if len(b) < Wd * Hd * 3: break
            self.last = Image.frombytes("RGB", (Wd, Hd), b); self.n += 1
        return self.last


def mosaico(fotos):
    m = Image.new("RGB", (Wd, Hd), GD); n = len(fotos)
    if n >= 5: cells = [(0, 0, 540, 640), (540, 0, 1080, 640), (0, 640, 540, 1280), (540, 640, 1080, 1280), (0, 1280, 1080, 1920)]
    elif n == 4: cells = [(0, 0, 540, 960), (540, 0, 1080, 960), (0, 960, 540, 1920), (540, 960, 1080, 1920)]
    elif n == 3: cells = [(0, 0, 1080, 640), (0, 640, 1080, 1280), (0, 1280, 1080, 1920)]
    elif n == 2: cells = [(0, 0, 1080, 960), (0, 960, 1080, 1920)]
    else: cells = [(0, 0, 1080, 1920)]
    for (x0, y0, x1, y1), f in zip(cells, fotos):
        im = Image.open(R(f)).convert("RGB"); r = max((x1 - x0) / im.width, (y1 - y0) / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        ox, oy = (im.width - (x1 - x0)) // 2, (im.height - (y1 - y0)) // 2
        m.paste(im.crop((ox, oy, ox + x1 - x0, oy + y1 - y0)), (x0, y0))
    return m


DEFS = f'''<defs>
<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<linearGradient id="bot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GD}" stop-opacity="0"/><stop offset="0.45" stop-color="{GD}" stop-opacity="0.82"/><stop offset="1" stop-color="{GD}" stop-opacity="0.95"/></linearGradient>
</defs>'''


def palabras(frases, P):
    """Reparte el tiempo de cada frase entre sus palabras (por longitud) y las agrupa en bloques de hasta 3."""
    out = []
    for fr, (t0, d) in zip(frases, P):
        ws = fr.split(); pesos = [len(w.strip(".,;:¿?¡!«»")) + 1.2 + (2.5 if w[-1] in ",;:" else 0) for w in ws]
        tot = sum(pesos); t = t0; tiempos = []
        for w, p_ in zip(ws, pesos):
            dw = d * p_ / tot; tiempos.append((w, t, t + dw)); t += dw
        bloque = []
        for k, (w, a, b) in enumerate(tiempos):
            bloque.append((w, a, b))
            corta = w[-1] in ",.;:?!" or len(bloque) == 3 or sum(len(x[0]) + 1 for x in bloque) > 17
            if corta or k == len(tiempos) - 1:
                fin = bloque[-1][2] + (0.25 if k == len(tiempos) - 1 else 0.02)
                out.append({"ini": bloque[0][1], "fin": fin, "pal": bloque}); bloque = []
    return out


def subtitulo(sub, t, y=1035, size=66):
    ws = [w for w, _, _ in sub["pal"]]
    gap = size * 0.28; anchos = [ancho("jost7", w, size) for w in ws]
    total = sum(anchos) + gap * (len(ws) - 1)
    while total > 960 and size > 40:
        size -= 4; gap = size * 0.28; anchos = [ancho("jost7", w, size) for w in ws]; total = sum(anchos) + gap * (len(ws) - 1)
    k = ease((t - sub["ini"]) / 0.12); sc = 0.9 + 0.1 * k
    x = 540 - total / 2; trazo = ""; relleno = ""
    for w, (_, a, b), aw in zip(ws, sub["pal"], anchos):
        if t < a - 0.02: col = None
        else: col = T if a - 0.02 <= t < b else W
        if col:
            pth, _ = line("jost7", w, size, y, col, x_center=x + aw / 2)
            trazo += pth.replace(f'fill="{col}"', 'fill="none" stroke="#151515" stroke-width="14" stroke-linejoin="round"')
            relleno += pth
        x += aw + gap
    return f'<g opacity="{k:.3f}" transform="translate(540,{y}) scale({sc:.3f}) translate(-540,{-y})">{trazo}{relleno}</g>'


class Reel:
    def __init__(self, spec, tmp):
        self.spec = spec; self.P, vd = preparar_voz(spec, tmp); self.tmp = tmp
        self.DUR = vd + 0.2
        E = spec["escenas"]; self.E = E
        self.cut = [0.0] + [self.P[e["desde_frase"]][0] - 0.15 for e in E[1:]] + [self.DUR]
        self.bg = []
        for i, e in enumerate(E):
            d = self.cut[i + 1] - self.cut[i] + XF
            if e["tipo"] == "cierre": self.bg.append(mosaico(e.get("fotos") or [e["foto"]]))
            elif "video" in e: self.bg.append(Video(e["video"], e.get("foco", 0.5), e.get("video_desde", 0), d))
            elif "fotos" in e:
                fs = e["fotos"]; fc = e.get("focos") or [e.get("foco", 0.5)] * len(fs)
                self.bg.append(Serie(fs, fc, i))
            else: self.bg.append(Foto(e["foto"], e.get("foco", 0.5), i % 2 == 0, 0.6 if i % 2 else -0.6))
        self.ov = {}
        self.subs = []
        if spec.get("subtitulos", False):
            gpath = spec.get("guion") or os.path.join(REPO, "guiones", os.path.basename(spec["audio"].rstrip("/")) + ".json")
            if os.path.exists(R(gpath)):
                frases = json.load(open(R(gpath), encoding="utf-8"))["frases"]
                if len(frases) == len(self.P): self.subs = palabras(frases, self.P)
                else: print("AVISO: el guion no cuadra con el audio; sin subtítulos")
            else: print("AVISO: no encuentro el guion; sin subtítulos")

    def frase(self, i): return self.P[i][0]

    def overlay(self, i, t):
        e = self.E[i]; s0 = self.cut[i]; tp = e["tipo"]; b = ""
        if tp == "gancho":
            cj = e["cajas"]; size = min(fit("bebas", c, 150, 860) for c in cj); y = 760 - (len(cj) - 2) * 90
            for j, c in enumerate(cj):
                b += boxed(c, size, y + j * size * 1.23, S if j % 2 == 0 else GD, GD if j % 2 == 0 else S, padx=30, pady=18)
            if e.get("pastilla"):
                yp = y + (len(cj) - 1) * size * 1.23 + 165
                b += el(pill(e["pastilla"], 540, yp, K, T, size=fit("bebas", e["pastilla"], 50, 840, 40), padx=36, pady=20, track=40),
                        self.frase(e.get("pastilla_frase", 1)) - 0.05, t, dy=30, d=0.3)
        elif tp in ("lugar", "dato", "texto"):
            b += f'<rect y="1080" width="{Wd}" height="{Hd-1080}" fill="url(#bot)"/>'
            if tp == "lugar":
                if e.get("num"):
                    b += el(f'<circle cx="540" cy="1270" r="46" fill="{T}"/>' + line("bebas", e["num"], 70, 1295, GD)[0], s0 + 0.05, t)
                b += el(line("dmserif", e["titulo"], fit("dmserif", e["titulo"], 104), 1430, W)[0], s0 + 0.12, t)
                if e.get("sub"): b += el(line("jost5", e["sub"], fit("jost5", e["sub"], 44), 1510, S)[0], s0 + 0.3, t)
            elif tp == "dato":
                b += el(line("bebas", e["cifra"], fit("bebas", e["cifra"], 260), 1380, S)[0], s0 + 0.05, t, dy=60)
                ls = partir("jost5", e.get("texto", ""), 50, 880)
                b += el(block("jost5", ls, 50, 1430, W, lh=1.2)[0], s0 + 0.3, t)
            else:
                ls = partir("dmserif", e["titulo"], 92, 900)
                y0 = 1500 - len(ls) * 92 * 1.08 - (60 if e.get("sub") else 0)
                b += el(block("dmserif", ls, 92, y0, W, lh=1.08)[0], s0 + 0.08, t)
                if e.get("sub"): b += el(line("jost5", e["sub"], fit("jost5", e["sub"], 44), 1515, S)[0], s0 + 0.3, t)
        elif tp == "cierre":
            b += f'<rect width="{Wd}" height="{Hd}" fill="{GD}" opacity="0.72"/>'
            b += el(line("bebas", e["titulo"], fit("bebas", e["titulo"], 260), 860, S)[0], s0 + 0.05, t, dy=60)
            if e.get("sub"): b += el(block("dmserif", e["sub"], 78, 920, W, lh=1.12)[0], s0 + 0.3, t)
            if e.get("pastilla"):
                b += el(pill(e["pastilla"], 540, 1290, GD, T, size=64, padx=48, pady=24, track=60), self.frase(e.get("pastilla_frase", e["desde_frase"])) - 0.1, t, dy=30)
        if self.subs and tp in ("lugar", "dato", "texto") and not e.get("sin_subtitulos"):
            for sub in self.subs:
                if sub["ini"] - 0.02 <= t < sub["fin"]:
                    b += subtitulo(sub, t); break
        return b

    def scene(self, i, t):
        e = self.E[i]; a, z = self.cut[i] - XF / 2, self.cut[i + 1] + XF / 2; src = self.bg[i]
        if isinstance(src, Image.Image): bg = src.copy()
        elif isinstance(src, Video): bg = src.at_frame(int(max(0, t - a) * FPS)).copy()
        else: bg = src.at((t - a) / (z - a))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}">{DEFS}'
               f'<rect width="{Wd}" height="300" fill="url(#top)"/>{self.overlay(i, t)}{chrome(W)}</svg>')
        ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=Wd, output_height=Hd))).convert("RGBA")
        bg = bg.convert("RGBA"); bg.alpha_composite(ov); return bg.convert("RGB")

    def frame(self, t):
        n = len(self.E); i = max(j for j in range(n) if self.cut[j] <= t)
        a = self.scene(i, t)
        if i > 0 and t < self.cut[i] + XF / 2:
            return Image.blend(self.scene(i - 1, t), a, ease((t - (self.cut[i] - XF / 2)) / XF))
        if i < n - 1 and t > self.cut[i + 1] - XF / 2:
            return Image.blend(a, self.scene(i + 1, t), ease((t - (self.cut[i + 1] - XF / 2)) / XF))
        return a


def pista_efectos(tmp, dur, cortes):
    """Whoosh suave en cada cambio de escena (sintetizado, sin derechos)."""
    sr = 44100; pista = np.zeros(int(sr * (dur + 1))); rng = np.random.default_rng(7)
    L = int(0.55 * sr); env = np.sin(np.linspace(0, np.pi, L)) ** 3
    for c in cortes:
        nz = rng.standard_normal(L); W_ = np.fft.rfft(nz); fr = np.fft.rfftfreq(L, 1 / sr)
        W_ *= np.exp(-((np.log(fr + 1) - np.log(1800)) ** 2) / 1.2); w = np.fft.irfft(W_, L) * env
        w = w / (np.abs(w).max() + 1e-9) * 0.5; a = int(max(0, c - 0.32) * sr); pista[a:a + L] += w[:len(pista) - a]
    import wave
    with wave.open(f"{tmp}/sfx.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
    return f"{tmp}/sfx.wav"


def mezclar(spec, tmp, voz, dur, out_audio, cortes=()):
    m = R(spec["musica"]); desde = spec.get("musica_desde", "auto"); vol = spec.get("musica_vol", 0.7)
    if desde == "auto":
        a = np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", m, "-t", "120", "-ac", "1", "-ar", "8000",
                                                   "-f", "f32le", "-"]), dtype=np.float32)
        rms = np.array([np.sqrt(np.mean(a[i:i + 8000] ** 2)) + 1e-9 for i in range(0, len(a) - 8000, 8000)])
        alto = np.percentile(rms, 70); desde = 0
        for i in range(8, len(rms) - 3):
            if all(rms[i:i + 3] >= alto * 0.7): desde = i; break
        print("Música desde", desde, "s")
    sfx = pista_efectos(tmp, dur, cortes)
    sh("ffmpeg", "-loglevel", "error", "-y", "-ss", str(desde), "-t", f"{dur:.2f}", "-i", m, "-i", voz, "-i", sfx, "-filter_complex",
       f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d=0.15,afade=t=out:st={dur-1.6:.2f}:d=1.6,volume={vol}[m];"
       f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[v1][v2];"
       f"[m][v2]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=450[md];[md]asplit=2[md1][mo];"
       f"[2:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.22[fx];"
       f"[v1][md1][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
       "-map", "[out]", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", out_audio, "-map", "[mo]", f"{tmp}/musica_sola.wav")

    def load(f):
        return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"]), dtype=np.float32)
    mu, vo = load(f"{tmp}/musica_sola.wav"), load(voz); n = min(len(mu), len(vo)); w = 800
    vr = np.array([np.sqrt(np.mean(vo[i:i + w] ** 2)) for i in range(0, n - w, w)])
    mr = np.array([np.sqrt(np.mean(mu[i:i + w] ** 2)) for i in range(0, n - w, w)])
    s = vr > 0.02; db = lambda x: 20 * np.log10(np.mean(x) + 1e-9)
    info = {"musica_bajo_voz_db": round(float(db(mr[s]) - db(vr[s])), 1), "musica_sube_en_huecos_db": round(float(db(mr[~s]) - db(mr[s])), 1), "musica_vol": round(vol, 3), "musica_desde": desde}
    print("Mezcla:", info)
    return info


def mezcla_ajustada(spec, tmp, voz, dur, out_audio, objetivo=-15.0, cortes=()):
    """Ajusta el volumen de la música hasta dejarla ~15 dB por debajo de la voz."""
    for _ in range(4):
        info = mezclar(spec, tmp, voz, dur, out_audio, cortes)
        if -17.5 <= info["musica_bajo_voz_db"] <= -12.5: return info
        spec["musica_vol"] = min(2.0, info["musica_vol"] * 10 ** ((objetivo - info["musica_bajo_voz_db"]) / 20))
        spec["musica_desde"] = info["musica_desde"]
    raise SystemExit("No consigo una mezcla correcta: revisar la música")


def main():
    spec_path = sys.argv[1]; spec = json.load(open(spec_path, encoding="utf-8"))
    out = os.path.join(REPO, "salida", spec["id"]); tmp = os.path.join(out, "tmp"); os.makedirs(tmp, exist_ok=True)
    r = Reel(spec, tmp)
    if "--stills" in sys.argv:
        ts = [0.0] + [((r.cut[i] + r.cut[i + 1]) / 2) for i in range(len(r.E))] + [r.cut[i] for i in range(1, len(r.E))] + [r.DUR - 0.1]
        ims = []
        for t in sorted(ts):
            im = r.frame(t); im.save(f"{out}/still_{t:05.2f}.png"); ims.append((t, im))
        cols = 5; rows = math.ceil(len(ims) / cols); sheet = Image.new("RGB", (cols * 432, rows * 768), "white")
        for j, (t, im) in enumerate(ims): sheet.paste(im.resize((432, 768)), ((j % cols) * 432, (j // cols) * 768))
        sheet.save(f"{out}/revision.png"); print("stills:", len(ims), f"{out}/revision.png"); return
    info = mezcla_ajustada(spec, tmp, f"{tmp}/voz.wav", r.DUR, f"{tmp}/mezcla.m4a", cortes=r.cut[1:-1])
    n = int(r.DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{tmp}/mudo_tmp.mp4"], stdin=subprocess.PIPE)
    for k in range(n):
        im = r.frame(k / FPS)
        if k == 0: im.save(f"{out}/portada.jpg", quality=92)
        buf = io.BytesIO(); im.save(buf, "BMP"); p.stdin.write(buf.getvalue())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit("Fallo al codificar el vídeo")
    sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{tmp}/mudo_tmp.mp4", "-i", f"{tmp}/mezcla.m4a", "-map", "0:v", "-map", "1:a",
       "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", f"{tmp}/final_tmp.mp4")
    os.replace(f"{tmp}/final_tmp.mp4", f"{out}/reel.mp4")
    lufs = subprocess.run(["ffmpeg", "-i", f"{out}/reel.mp4", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    il = [l for l in lufs.splitlines() if l.strip().startswith("I:")][-1]
    json.dump({"duracion": round(dur_of(f"{out}/reel.mp4"), 2), "lufs": il.strip(), **info}, open(f"{out}/reel_info.json", "w"))
    print("OK", f"{out}/reel.mp4", il.strip())


if __name__ == "__main__":
    main()
