"""Diseña el post del día (1080x1440 para Instagram y TikTok, recorte 1080x1350 para Facebook).

Uso: python3 sistema/post.py piezas/AAAA-MM-DD/post.json

Ficha:
{"id": "2026-12-06-baelo", "tipo": "ficha" | "dato" | "foto" | "efemeride", "seccion": "RINCONES",
 "pastilla": "RINCONES · PLAN PARA EL PUENTE", "titulo": "Baelo Claudia", "sub": "Una ciudad romana a pie de playa",
 "lugar": "Bolonia · Tarifa", "filas": [["QUÉ ES", "..."], ...],      # ficha
 "cifra": "14,4 KM", "texto": "separan Europa de África ...",          # dato
 "anio": "1704", "texto": "...",                                       # efeméride
 "foto": "medios/.../x.jpg", "foco": 0.5,                              # foto
 "fondo": "arena" | "verde" | "andalucia"}
Todo el texto queda entre y=45 y y=1395 para que el recorte de Facebook no corte nada.
"""
import sys, os, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import line, block, pill, partir, ancho, text_bbox, G, S, T, K, W, GD, ANDALUCIA
import cairosvg
from PIL import Image

PW, PH = 1080, 1440
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAXW = PW - 168


def R(p): return p if os.path.isabs(p) else os.path.join(REPO, p)


def fit(font, text, size, maxw=MAXW, track=0):
    while ancho(font, text, size, track) > maxw and size > 20: size -= 2
    return size


def foot(fg, label):
    p, _ = line("dmserif", "El Campogibraltareño", 36, PH - 92, fg, align="left", x_left=84)
    x0, _, x1, _ = text_bbox("bebas", label, 36, 80)
    q, _ = line("bebas", label, 36, PH - 92, fg, x_center=PW - 84 - (x1 - x0) / 2, track=80)
    return p + q + f'<rect x="84" y="{PH-150}" width="{PW-168}" height="2" fill="{fg}" opacity="0.35"/>'


def olas(y, c1, c2):
    out = ""
    for i, yv in enumerate((y, y + 28)):
        out += f'<path d="M420,{yv} q30,-14 60,0 t60,0 t60,0 t60,0" fill="none" stroke="{c1 if i == 0 else c2}" stroke-width="8" stroke-linecap="round"/>'
    return out


def render(p):
    tipo = p["tipo"]; fondo = {"arena": S, "verde": G, "andalucia": ANDALUCIA}[p.get("fondo", "arena")]
    claro = fondo == S
    tit, txt, acc = (G, K, GD) if claro else (S, W, S)
    pf, pb = (S, G) if claro else (fondo, S)
    b = ""; bg_img = None
    if p.get("pastilla"): b += pill(p["pastilla"], 540, 230, pf, pb, size=fit("bebas", p["pastilla"], 44, MAXW - 80, 60))
    if tipo == "ficha":
        ls = partir("dmserif", p["titulo"], 132, MAXW)
        t, y = block("dmserif", ls, 132, 340, tit, lh=1.05); b += t
        if p.get("sub"):
            s, y = block("jost5", partir("jost5", p["sub"], 56, 760), 56, y + 70, txt, lh=1.2); b += s
        if p.get("lugar"):
            s, y = block("jost5", [p["lugar"]], 42, y + 60, acc); b += s
        b += olas(y + 105, T, G if claro else S)
        yy = max(930, y + 230); filas = p.get("filas", [])
        if yy + 128 * (len(filas) - 1) + 60 > 1270: raise SystemExit("Demasiadas filas para la ficha")
        for j, (k_, v) in enumerate(filas):
            b += line("bebas", k_, 40, yy, tit, align="left", x_left=84, track=80)[0]
            b += line("jost5", v, fit("jost5", v, 42), yy + 56, txt, align="left", x_left=84)[0]
            if j < len(filas) - 1: b += f'<rect x="84" y="{yy+86}" width="{PW-168}" height="1.5" fill="{tit}" opacity="0.3"/>'
            yy += 128
    elif tipo in ("dato", "efemeride"):
        big = p["cifra"] if tipo == "dato" else p["anio"]
        b += line("bebas", big, fit("bebas", big, 360), 700, tit)[0]
        if p.get("titulo"): b += line("dmserif", p["titulo"], fit("dmserif", p["titulo"], 72), 830, tit)[0]; y0 = 900
        else: y0 = 790
        ls = partir("jost5", p["texto"], 54, 860)
        if len(ls) > 6: raise SystemExit("Texto demasiado largo para el post")
        b += block("jost5", ls, 54, y0, txt, lh=1.25)[0]
    elif tipo == "foto":
        im = Image.open(R(p["foto"])).convert("RGB"); w, h = im.size; foco = p.get("foco", 0.5)
        if w / h > 3 / 4:
            cw = h * 3 / 4; x0 = max(0, min(w - cw, foco * w - cw / 2)); im = im.crop((int(x0), 0, int(x0 + cw), h))
        else:
            ch = w * 4 / 3; y0 = max(0, (h - ch) * foco); im = im.crop((0, int(y0), w, int(y0 + ch)))
        bg_img = im.resize((PW, PH), Image.LANCZOS); tit, txt = S, W
        b = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#005A5E" stop-opacity="0"/>'
             '<stop offset="0.35" stop-color="#005A5E" stop-opacity="0.8"/><stop offset="1" stop-color="#005A5E" stop-opacity="0.95"/></linearGradient>'
             '<linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>'
             f'<rect width="{PW}" height="300" fill="url(#t)"/><rect y="640" width="{PW}" height="{PH-640}" fill="url(#g)"/>')
        if p.get("pastilla"): b += pill(p["pastilla"], 540, 150, GD, T, size=fit("bebas", p["pastilla"], 44, MAXW - 80, 60))
        ls = partir("dmserif", p["titulo"], 104, MAXW); n = len(ls)
        y = 1250 - n * 104 * 1.06 - (len(partir("jost5", p.get("sub", ""), 48, 880)) * 60 if p.get("sub") else 0)
        t, y = block("dmserif", ls, 104, y, W, lh=1.06); b += t
        if p.get("sub"): b += block("jost5", partir("jost5", p["sub"], 48, 880), 48, y + 50, S, lh=1.25)[0]
        claro = False; tit = S
    b += foot(tit if tipo != "foto" else W, p.get("seccion", "EL CAMPO"))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}">'
           + ("" if bg_img else f'<rect width="{PW}" height="{PH}" fill="{fondo}"/>') + b + "</svg>")
    ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=PW, output_height=PH))).convert("RGBA")
    base = (bg_img or Image.new("RGB", (PW, PH), fondo)).convert("RGBA"); base.alpha_composite(ov)
    return base.convert("RGB")


def main():
    p = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.join(REPO, "salida", p["id"]); os.makedirs(out, exist_ok=True)
    im = render(p); im.save(f"{out}/post_3x4.jpg", quality=93)
    im.crop((0, 45, PW, 45 + 1350)).save(f"{out}/post_4x5.jpg", quality=93)
    print("OK", out)


if __name__ == "__main__":
    main()
