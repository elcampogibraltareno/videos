"""Stories del día (1080x1920): el tiempo (AEMET), una de valor y una de «síguenos».

Uso: python3 sistema/historias.py piezas/AAAA-MM-DD/historias.json

Ficha:
{"id": "2026-12-24-historias",
 "tiempo": true,                                   # usa radar/tiempo/<fecha>.json
 "fondo_tiempo": "medios/.../mar.jpg",             # opcional, foto de fondo
 "valor": {"foto": "...", "pastilla": "¿SABÍAS QUE...?", "titulo": "...", "texto": "..."},
 "cta": {"foto": "...", "texto": "Cada día, un rincón, una historia o un dato del Campo"}}
Zonas seguras: nada importante por encima de y=260 ni por debajo de y=1600 (ahí va la interfaz de Instagram).
"""
import sys, os, io, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import line, block, pill, partir, ancho, mark, G, S, T, K, W, GD
import cairosvg
from PIL import Image, ImageFilter

SW, SH = 1080, 1920
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def R(p): return p if os.path.isabs(p) else os.path.join(REPO, p)


def fit(font, text, size, maxw=900, track=0):
    while ancho(font, text, size, track) > maxw and size > 20: size -= 2
    return size


def fondo(path, foco=0.5, oscuro=0.55, desenfoque=0):
    if not path: return Image.new("RGB", (SW, SH), G)
    im = Image.open(R(path)).convert("RGB"); w, h = im.size
    if w / h > SW / SH:
        cw = h * SW / SH; x0 = max(0, min(w - cw, foco * w - cw / 2)); im = im.crop((int(x0), 0, int(x0 + cw), h))
    im = im.resize((SW, SH), Image.LANCZOS)
    if desenfoque: im = im.filter(ImageFilter.GaussianBlur(desenfoque))
    return Image.blend(im, Image.new("RGB", (SW, SH), (0, 60, 63)), oscuro)


def componer(base, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}">{body}</svg>'
    ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=SW, output_height=SH))).convert("RGBA")
    b = base.convert("RGBA"); b.alpha_composite(ov); return b.convert("RGB")


def cabecera():
    return mark(W, 540 - 45, 260, 90) + line("dmserif", "El Campogibraltareño", 36, 405, W)[0]


def historia_tiempo(fecha, fondo_path=None):
    d = json.load(open(R(f"radar/tiempo/{fecha}.json"), encoding="utf-8"))
    f = datetime.date.fromisoformat(fecha)
    base = fondo(fondo_path, oscuro=0.62, desenfoque=6)
    b = cabecera() + pill("EL TIEMPO HOY", 540, 480, GD, T, size=46)
    b += line("dmserif", f"{DIAS[f.weekday()].capitalize()}, {f.day} de {MESES[f.month - 1]}", 64, 600, W)[0]
    b += line("bebas", "MÁX", 30, 680, "#cfe9e6", x_center=720, track=60)[0] + line("bebas", "MÍN", 30, 680, "#cfe9e6", x_center=812, track=60)[0]
    b += line("bebas", "LLUVIA", 30, 680, "#cfe9e6", x_center=920, track=60)[0]
    y = 705
    orden = ["Algeciras", "La Línea", "San Roque", "Los Barrios", "Tarifa"]
    filas = [(n, d["municipios"][n][0]) for n in orden if isinstance(d["municipios"].get(n), list) and d["municipios"][n]]
    if len(filas) < 4: raise SystemExit("Faltan datos de AEMET para la story del tiempo")
    for n, h in filas:
        b += f'<rect x="90" y="{y}" width="900" height="94" rx="20" fill="#000" opacity="0.22"/>'
        b += line("jost5", n, 44, y + 61, W, align="left", x_left=124)[0]
        b += line("bebas", f"{h['tmax']}°", 60, y + 68, S, x_center=720)[0]
        b += line("bebas", f"{h['tmin']}°", 48, y + 70, "#9fd9d4", x_center=812)[0]
        b += line("jost5", f"{h['lluvia_prob']} %", 34, y + 64, T if h["lluvia_prob"] >= 30 else "#cfe9e6", x_center=920)[0]
        y += 108
    t = dict(filas).get("Tarifa")
    if t:
        viento = f"Viento en Tarifa: {t['viento']}, {t['viento_kmh']} km/h" + (f" (rachas de {t['rachas_kmh']})" if t["rachas_kmh"] else "")
        t_, y = block("jost5", partir("jost5", viento, 40, 880), 40, y + 30, S, lh=1.25); b += t_
    if d.get("avisos"):
        ev = sorted(set(a["evento"] for a in d["avisos"] if a.get("evento")))[0]
        import re
        m = re.match(r"Aviso de (.+?) de nivel (\w+)", ev)
        if m:
            fen = {"costeros": "fenómenos costeros"}.get(m.group(1), m.group(1))
            ev = f"Aviso {m.group(2)} por {fen}"
        b += pill(ev.upper()[:42], 540, y + 90, K, "#F2C94C", size=fit("bebas", ev.upper()[:42], 40, 820, 40))
        if y + 90 > 1500: raise SystemExit("La story del tiempo no cabe")
    b += line("jost4", "Fuente: AEMET", 30, 1580, "#cfe9e6")[0]
    return componer(base, b)


def historia_valor(v):
    base = fondo(v.get("foto"), v.get("foco", 0.5), oscuro=0.45)
    b = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#005A5E" stop-opacity="0"/>'
         '<stop offset="0.5" stop-color="#005A5E" stop-opacity="0.85"/><stop offset="1" stop-color="#005A5E" stop-opacity="0.95"/></linearGradient></defs>'
         f'<rect y="760" width="{SW}" height="{SH-760}" fill="url(#g)"/>') + cabecera()
    tl = partir("dmserif", v["titulo"], 96, 900); tx = partir("jost5", v.get("texto", ""), 48, 880) if v.get("texto") else []
    y = 1560 - len(tl) * 96 * 1.06 - len(tx) * 62 - 140
    if v.get("pastilla"): b += pill(v["pastilla"], 540, y, GD, T, size=fit("bebas", v["pastilla"], 46, 800, 60))
    t, y2 = block("dmserif", tl, 96, y + 70, W, lh=1.06); b += t
    if tx: b += block("jost5", tx, 48, y2 + 46, S, lh=1.28)[0]
    return componer(base, b)


def historia_cta(c):
    base = fondo(c.get("foto"), c.get("foco", 0.5), oscuro=0.7, desenfoque=10)
    b = line("dmserif", "El Campogibraltareño", 36, 405, W)[0] + mark(S, 540 - 170, 480, 340)
    b += block("dmserif", ["¿Todavía no", "nos sigues?"], 104, 960, W, lh=1.05)[0]
    tx = partir("jost5", c.get("texto", "Cada día, un rincón, una historia o un dato del Campo de Gibraltar"), 48, 860)
    b += block("jost5", tx, 48, 1250, S, lh=1.28)[0]
    b += pill("SÍGUENOS", 540, 1490, GD, T, size=58, padx=56, pady=26)
    return componer(base, b)


def main():
    p = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.join(REPO, "salida", p["id"]); os.makedirs(out, exist_ok=True)
    fecha = p.get("fecha") or p["id"][:10]; ims = []
    if p.get("tiempo", True): ims.append(("1_tiempo", historia_tiempo(fecha, p.get("fondo_tiempo"))))
    if p.get("valor"): ims.append(("2_valor", historia_valor(p["valor"])))
    ims.append(("3_siguenos", historia_cta(p.get("cta", {}))))
    for n, im in ims: im.save(f"{out}/story_{n}.jpg", quality=92)
    hoja = Image.new("RGB", (len(ims) * 370, 640), "white")
    for i, (_, im) in enumerate(ims): hoja.paste(im.resize((360, 640)), (i * 370, 0))
    hoja.save(f"{out}/revision_stories.jpg", quality=88); print("OK", len(ims), "stories", out)


if __name__ == "__main__":
    main()
