"""Carrusel del día: láminas 1080x1440 (Instagram y TikTok) y su recorte 1080x1350 (Facebook).

Uso: python3 sistema/carrusel.py piezas/AAAA-MM-DD/carrusel.json

Ficha:
{"id": "2026-12-23-miradores", "seccion": "RINCONES",
 "portada": {"foto": "medios/.../a.jpg", "foco": 0.5, "pastilla": "5 MIRADORES", "titulo": "Donde mejor se ve África",
             "sub": "sin salir del Campo"},
 "laminas": [
   {"tipo": "foto", "foto": "...", "foco": 0.5, "num": "1", "titulo": "Mirador del Estrecho", "texto": "Texto corto, 2 o 3 líneas."},
   {"tipo": "dato", "cifra": "14 KM", "titulo": "...", "texto": "...", "fondo": "verde"}
 ],
 "cierre": {"titulo": "¿Cuál te falta?", "texto": "Guárdalo para tu próxima escapada"}}
De 5 a 8 láminas en total. La portada no lleva marca (va limpia, como pide Javi); el resto sí.
Todo el texto queda entre y=45 y y=1395 para el recorte de Facebook.
"""
import sys, os, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import line, block, pill, partir, ancho, mark, G, S, T, K, W, GD
import cairosvg
from PIL import Image, ImageStat

PW, PH = 1080, 1440
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def R(p): return p if os.path.isabs(p) else os.path.join(REPO, p)


def fit(font, text, size, maxw=912, track=0):
    while ancho(font, text, size, track) > maxw and size > 20: size -= 2
    return size


def foto(path, w, h, foco=0.5):
    im = Image.open(R(path)).convert("RGB"); iw, ih = im.size
    if iw / ih > w / h:
        cw = ih * w / h; x0 = max(0, min(iw - cw, foco * iw - cw / 2)); im = im.crop((int(x0), 0, int(x0 + cw), ih))
    else:
        ch = iw * h / w; y0 = max(0, (ih - ch) * 0.45); im = im.crop((0, int(y0), iw, int(y0 + ch)))
    return im.resize((w, h), Image.LANCZOS)


def componer(base, svg_body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}">{svg_body}</svg>'
    ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=PW, output_height=PH))).convert("RGBA")
    b = base.convert("RGBA"); b.alpha_composite(ov); return b.convert("RGB")


def marca_auto(img, x, y, size):
    """Elige la marca blanca o verde oscuro según la luminosidad de la zona de la foto donde va."""
    zona = img.crop((int(x), int(y), int(x + size), int(y + size * 1.2))).convert("L")
    luz = ImageStat.Stat(zona).mean[0]
    col = W if luz < 150 else GD
    sombra = K if col == W else W
    return f'<g opacity="0.3">{mark(sombra, x + 2, y + 2, size)}</g>' + mark(col, x, y, size)


def pie(fg, seccion, i, n):
    # La C se apoya en la misma línea base que el nombre, como una letra más (glifo: x 31-69 %, y 21-77 % de su caja)
    MS = 60; base_y = PH - 92
    m = mark(fg, 72 - 0.312 * MS, base_y - 0.772 * MS, MS)
    p, _ = line("dmserif", "El Campogibraltareño", 32, base_y, fg, align="left", x_left=72 + 0.376 * MS + 14)
    q, _ = line("bebas", f"{i}/{n}", 34, PH - 92, fg, x_center=PW - 72 - 25, track=60)
    return m + p + q


def flecha(fg, x, y):
    return (f'<g transform="translate({x},{y})"><path d="M0,0 L44,0 M30,-14 L44,0 L30,14" fill="none" stroke="{fg}" '
            f'stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')


def portada(p, n):
    base = foto(p["foto"], PW, PH, p.get("foco", 0.5))
    b = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#005A5E" stop-opacity="0"/>'
         '<stop offset="0.45" stop-color="#005A5E" stop-opacity="0.75"/><stop offset="1" stop-color="#005A5E" stop-opacity="0.96"/></linearGradient></defs>'
         f'<rect y="620" width="{PW}" height="{PH-620}" fill="url(#g)"/>')
    ls = partir("dmserif", p["titulo"], 112, 920); sub = partir("jost5", p.get("sub", ""), 50, 900) if p.get("sub") else []
    y = 1290 - len(ls) * 112 * 1.04 - len(sub) * 62 - (90 if p.get("pastilla") else 0)
    if p.get("pastilla"):
        b += pill(p["pastilla"], 540, y + 20, GD, T, size=fit("bebas", p["pastilla"], 46, 800, 60)); y += 90
    t, y = block("dmserif", ls, 112, y, W, lh=1.04); b += t
    if sub: b += block("jost5", sub, 50, y + 40, S, lh=1.24)[0]
    # Pie de la portada igual que el de las láminas: la C abajo a la izquierda y «DESLIZA →» a la derecha,
    # siempre sobre el degradado oscuro.
    MS = 60; by = PH - 92
    b += mark(S, 72 - 0.312 * MS, by - 0.772 * MS, MS)
    b += line("bebas", "DESLIZA", 34, by, S, x_center=PW - 72 - 150, track=120)[0] + flecha(S, PW - 72 - 62, by - 12)
    return componer(base, b)


def lamina(l, i, n, seccion):
    if l.get("tipo") == "dato":
        fondo = G if l.get("fondo", "verde") == "verde" else S
        claro = fondo == S; tit, txt = (G, K) if claro else (S, W)
        base = Image.new("RGB", (PW, PH), fondo)
        b = line("bebas", l["cifra"], fit("bebas", l["cifra"], 330), 700, tit)[0]
        y = 790
        if l.get("titulo"): b += line("dmserif", l["titulo"], fit("dmserif", l["titulo"], 70), 830, tit)[0]; y = 900
        ls = partir("jost5", l.get("texto", ""), 50, 860)
        if len(ls) > 6: raise SystemExit("Texto demasiado largo en la lámina de dato")
        b += block("jost5", ls, 50, y, txt, lh=1.28)[0] + pie(tit, seccion, i, n)
        return componer(base, b)
    # lámina de foto: foto arriba y texto en arena abajo
    base = Image.new("RGB", (PW, PH), S); base.paste(foto(l["foto"], PW, 860, l.get("foco", 0.5)), (0, 0))
    b = ""
    if l.get("num"):
        b += f'<circle cx="120" cy="860" r="52" fill="{T}"/>' + line("bebas", l["num"], 76, 887, GD, x_center=120)[0]
    tl = partir("dmserif", l["titulo"], 74, 900)
    t, y = block("dmserif", tl, 74, 950, G, lh=1.05, align="left", x_left=84); b += t
    ls = partir("jost5", l.get("texto", ""), 44, 900)
    if y + 40 + len(ls) * 56 > 1320: raise SystemExit(f"Lámina {i}: el texto no cabe, acórtalo")
    b += block("jost5", ls, 44, y + 40, K, lh=1.3, align="left", x_left=84)[0]
    b += pie(G, seccion, i, n)
    return componer(base, b)


def cierre(c, i, n):
    base = Image.new("RGB", (PW, PH), G)
    b = mark(S, 540 - 130, 330, 260)
    ls = partir("dmserif", c.get("titulo", "¿Te ha gustado?"), 96, 900)
    t, y = block("dmserif", ls, 96, 680, W, lh=1.06); b += t
    if c.get("texto"): b += block("jost5", partir("jost5", c["texto"], 50, 860), 50, y + 50, S, lh=1.25)[0]
    b += pill("SÍGUENOS PARA MÁS DEL CAMPO", 540, 1180, GD, T, size=44)
    b += pie(S, "", i, n)
    return componer(base, b)


def main():
    p = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.join(REPO, "salida", p["id"]); os.makedirs(out, exist_ok=True)
    n = 1 + len(p["laminas"]) + 1
    if not 5 <= n <= 10: raise SystemExit("El carrusel debe tener entre 5 y 10 láminas")
    ims = [portada(p["portada"], n)] + [lamina(l, i + 2, n, p.get("seccion", "")) for i, l in enumerate(p["laminas"])] + [cierre(p.get("cierre", {}), n, n)]
    for i, im in enumerate(ims, 1):
        im.save(f"{out}/lamina_{i:02d}_3x4.jpg", quality=93)
        im.crop((0, 45, PW, 45 + 1350)).save(f"{out}/lamina_{i:02d}_4x5.jpg", quality=93)
    hoja = Image.new("RGB", (len(ims) * 370, 493), "white")
    for i, im in enumerate(ims): hoja.paste(im.resize((360, 480)), (i * 370, 0))
    hoja.save(f"{out}/revision_carrusel.jpg", quality=88); print("OK", n, "láminas", out)


if __name__ == "__main__":
    main()
