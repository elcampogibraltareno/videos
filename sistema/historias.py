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
    # AEMET a primera hora aún da el día anterior como primer elemento: se busca el día de hoy por su fecha
    def de_hoy(v): return next((x for x in v if x.get("fecha") == fecha), None) if isinstance(v, list) else None
    filas = [(n, de_hoy(d["municipios"].get(n))) for n in orden]
    filas = [(n, h) for n, h in filas if h]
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
    # Solo los avisos que tocan HOY (un aviso de mañana no es «el tiempo hoy»); con la hora si empieza más tarde
    hoy_av = [a for a in d.get("avisos", []) if a.get("inicio") and a["inicio"][:10] <= fecha <= (a.get("fin") or a["inicio"])[:10]]
    if hoy_av:
        import re
        a = sorted(hoy_av, key=lambda a: a["inicio"])[0]; ev = a["evento"] or ""
        m = re.match(r"Aviso de (.+?) de nivel (\w+)", ev)
        if m:
            fen = {"costeros": "fenómenos costeros"}.get(m.group(1), m.group(1))
            ev = f"Aviso {m.group(2)} por {fen}"
        if a["inicio"][:10] == fecha and a["inicio"][11:16] > "09:00": ev += f" desde las {a['inicio'][11:16]}"
        b += pill(ev.upper()[:64], 540, y + 90, K, "#F2C94C", size=fit("bebas", ev.upper()[:64], 40, 860, 40))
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


NIVEL = {"amarillo": ("#F2C94C", K), "naranja": ("#F2994A", K), "rojo": ("#D64545", W)}


def historia_alerta(a):
    """Alerta en grande: siempre la primera story del día. a = {nivel, titulo, texto, fuente}."""
    fc, tc = NIVEL.get(a.get("nivel", "amarillo"), NIVEL["amarillo"])
    base = Image.new("RGB", (SW, SH), fc)
    b = mark(tc, 540 - 45, 260, 90) + line("dmserif", "El Campogibraltareño", 36, 405, tc)[0]
    b += f'<circle cx="540" cy="640" r="120" fill="{tc}" opacity="0.12"/>' + line("bebas", "!", 190, 710, tc)[0]
    b += pill(f"AVISO {a.get('nivel','amarillo').upper()}", 540, 860, tc, fc, size=50)
    t, y = block("dmserif", partir("dmserif", a["titulo"], 96, 900), 96, 1010, tc, lh=1.06); b += t
    if a.get("texto"): b += block("jost5", partir("jost5", a["texto"], 46, 880), 46, y + 50, tc, lh=1.3)[0]
    b += line("jost4", f"Fuente: {a.get('fuente', 'AEMET')}", 30, 1580, tc)[0]
    return componer(base, b)


def historia_adelanto(v):
    """Adelanto del reel o carrusel del día: su portada como tarjeta. v = {portada, hora, foto?}."""
    base = fondo(v.get("foto"), v.get("foco", 0.5), oscuro=0.7, desenfoque=14)
    por = Image.open(R(v["portada"])).convert("RGB")
    cw = 560; ch = int(cw * por.height / por.width); ch = min(ch, 1000)
    por = por.resize((cw, int(cw * por.height / por.width)), Image.LANCZOS).crop((0, 0, cw, ch))
    msk = Image.new("L", (cw, ch), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(msk).rounded_rectangle((0, 0, cw - 1, ch - 1), 28, fill=255)
    x0, y0 = (SW - cw) // 2, 330
    sombra = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(sombra).rounded_rectangle((x0 + 10, y0 + 18, x0 + cw + 10, y0 + ch + 18), 28, fill=(0, 0, 0, 110))
    base = base.convert("RGBA"); base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18))); base = base.convert("RGB")
    base.paste(por, (x0, y0), msk)
    b = line("dmserif", "El Campogibraltareño", 36, 270, W)[0]
    tx = v.get("texto") or (f"Hoy a las {v['hora']}, en el perfil" if v.get("hora") else "Hoy, en el perfil")
    b += pill(tx.upper(), 540, y0 + ch + 110, GD, T, size=fit("bebas", tx.upper(), 50, 820, 60))
    return componer(base, b)


def historia_efemeride(e):
    """Un día como hoy: año en grande sobre foto. e = {foto, anio, titulo, texto}."""
    base = fondo(e.get("foto"), e.get("foco", 0.5), oscuro=0.6, desenfoque=e.get("desenfoque", 0))
    b = cabecera() + pill("UN DÍA COMO HOY", 540, 560, GD, T, size=46)
    b += line("bebas", str(e["anio"]), 260, 860, S, track=40)[0]
    t, y = block("dmserif", partir("dmserif", e["titulo"], 80, 900), 80, 1010, W, lh=1.08); b += t
    if e.get("texto"): b += block("jost5", partir("jost5", e["texto"], 44, 860), 44, y + 100, S, lh=1.3)[0]
    return componer(base, b)


def historia_palabra(p):
    """Palabra del Campo (semanal). p = {palabra, categoria, significado, ejemplo}."""
    base = Image.new("RGB", (SW, SH), S)
    b = mark(G, 540 - 45, 260, 90) + line("dmserif", "El Campogibraltareño", 36, 405, G)[0]
    b += pill("PALABRA DEL CAMPO", 540, 560, G, S, size=46)
    b += line("dmserif", p["palabra"], fit("dmserif", p["palabra"], 150, 920), 820, G)[0]
    if p.get("categoria"): b += line("jost4", p["categoria"], 38, 900, GD)[0]
    t, y = block("jost5", partir("jost5", p["significado"], 50, 880), 50, 1040, K, lh=1.3); b += t
    if p.get("ejemplo"):
        b += f'<rect x="120" y="{y + 40}" width="6" height="{len(partir("jost4", p["ejemplo"], 44, 800)) * 58 + 10}" fill="{T}"/>'
        b += block("jost4", partir("jost4", p["ejemplo"], 44, 800), 44, y + 90, GD, lh=1.3, align="left", x_left=160)[0]
    b += line("jost4", "¿La usas? Respóndenos", 34, 1580, GD)[0]
    return componer(base, b)


def historia_agenda(a):
    """Hoy en el Campo: hasta 4 planes. a = {foto, titulo?, planes:[{hora, que, donde}]}."""
    base = fondo(a.get("foto"), a.get("foco", 0.5), oscuro=0.7, desenfoque=8)
    b = cabecera() + pill(a.get("titulo", "HOY EN EL CAMPO"), 540, 520, GD, T, size=46)
    alt = sum(70 + len(partir("dmserif", pl["que"], 50, 640)[:2]) * 58 + 64 for pl in a["planes"][:4])
    y = max(640, int(1080 - alt / 2))
    for pl in a["planes"][:4]:
        q = partir("dmserif", pl["que"], 50, 640)[:2]; h = 70 + len(q) * 58 + 40
        b += f'<rect x="90" y="{y}" width="900" height="{h}" rx="24" fill="#000" opacity="0.25"/>'
        b += line("bebas", pl.get("hora", ""), 58, y + 92, T, x_center=200)[0]
        b += block("dmserif", q, 50, y + 70, W, lh=1.1, align="left", x_left=300)[0]
        b += line("jost4", pl.get("donde", ""), 34, y + 70 + len(q) * 58 + 12, S, align="left", x_left=300)[0]
        y += h + 24
    if y > 1560: raise SystemExit("La agenda no cabe: deja menos planes")
    return componer(base, b)


def historia_pregunta(q):
    """Día del juego (semanal). Pregunta con 3 opciones; la respuesta va en la story siguiente."""
    base = fondo(q.get("foto"), q.get("foco", 0.5), oscuro=0.72, desenfoque=8)
    b = cabecera() + pill(q.get("pastilla", "EL JUEGO DEL CAMPO"), 540, 520, GD, T, size=46)
    t, y = block("dmserif", partir("dmserif", q["pregunta"], 84, 900), 84, 680, W, lh=1.08); b += t
    y += 90
    for i, o in enumerate(q["opciones"][:3]):
        b += f'<rect x="120" y="{y}" width="840" height="118" rx="59" fill="{S}"/>'
        b += f'<circle cx="190" cy="{y + 59}" r="40" fill="{G}"/>' + line("bebas", "ABC"[i], 52, y + 78, S, x_center=190)[0]
        b += line("jost5", o, fit("jost5", o, 46, 640), y + 75, K, align="left", x_left=260)[0]
        y += 146
    b += line("jost5", "Piénsalo y pasa a la siguiente", 40, y + 70, S)[0]
    return componer(base, b)


def historia_respuesta(q):
    base = fondo(q.get("foto"), q.get("foco", 0.5), oscuro=0.55)
    b = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#005A5E" stop-opacity="0"/>'
         '<stop offset="0.45" stop-color="#005A5E" stop-opacity="0.9"/><stop offset="1" stop-color="#005A5E" stop-opacity="0.97"/></linearGradient></defs>'
         f'<rect y="700" width="{SW}" height="{SH-700}" fill="url(#g)"/>') + cabecera()
    ok = q["opciones"][q["correcta"]]
    b += pill("LA RESPUESTA", 540, 1000, GD, T, size=46)
    t, y = block("dmserif", partir("dmserif", f"{'ABC'[q['correcta']]}. {ok}", 90, 900), 90, 1140, W, lh=1.06); b += t
    if q.get("explicacion"): b += block("jost5", partir("jost5", q["explicacion"], 44, 880), 44, y + 44, S, lh=1.3)[0]
    b += line("jost4", "¿Acertaste? Cuéntanoslo", 34, 1580, S)[0]
    return componer(base, b)


def historia_adivina(a):
    """Adivina el sitio: detalle ampliado de la foto. a = {foto, zoom:[x0,y0,x1,y1] en 0-1, lugar, texto}."""
    im = Image.open(R(a["foto"])).convert("RGB"); w, h = im.size
    x0, y0, x1, y1 = a["zoom"]; det = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    base = Image.new("RGB", (SW, SH), GD)
    dw = 900; dh = int(dw * det.height / det.width); dh = min(dh, 900)
    base.paste(det.resize((dw, dh), Image.LANCZOS), (90, 560))
    b = cabecera() + pill("ADIVINA EL SITIO", 540, 480, GD, T, size=46)
    b += f'<rect x="90" y="560" width="900" height="{dh}" fill="none" stroke="{S}" stroke-width="6"/>'
    b += block("dmserif", ["¿Sabes dónde es?"], 84, 560 + dh + 130, W)[0]
    b += line("jost5", "La respuesta, en la siguiente", 40, 560 + dh + 270, S)[0]
    return componer(base, b)


def historia_revela(a):
    return historia_valor({"foto": a["foto"], "foco": a.get("foco", 0.5), "pastilla": "ERA...", "titulo": a["lugar"], "texto": a.get("texto", "")})


TIPOS = {"alerta": historia_alerta, "adelanto": historia_adelanto, "efemeride": historia_efemeride,
         "palabra": historia_palabra, "agenda": historia_agenda, "pregunta": historia_pregunta,
         "respuesta": historia_respuesta, "adivina": historia_adivina, "revela": historia_revela,
         "valor": historia_valor, "cta": historia_cta}


def main():
    p = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.join(REPO, "salida", p["id"]); os.makedirs(out, exist_ok=True)
    fecha = p.get("fecha") or p["id"][:10]; ims = []
    if "stories" in p:
        # Orden libre, sin número fijo. El tiempo es {"tipo":"tiempo"}; la alerta, si la hay, va la primera.
        for k, st in enumerate(p["stories"], 1):
            tp = st["tipo"]
            im = historia_tiempo(fecha, st.get("fondo")) if tp == "tiempo" else TIPOS[tp](st)
            ims.append((f"{k:02d}_{tp}", im))
    else:
        if p.get("tiempo", True): ims.append(("1_tiempo", historia_tiempo(fecha, p.get("fondo_tiempo"))))
        if p.get("valor"): ims.append(("2_valor", historia_valor(p["valor"])))
        ims.append(("3_siguenos", historia_cta(p.get("cta", {}))))
    for n, im in ims: im.save(f"{out}/story_{n}.jpg", quality=92)
    filas = (len(ims) + 4) // 5
    hoja = Image.new("RGB", (min(len(ims), 5) * 370, filas * 650), "white")
    for i, (_, im) in enumerate(ims): hoja.paste(im.resize((360, 640)), ((i % 5) * 370, (i // 5) * 650))
    hoja.save(f"{out}/revision_stories.jpg", quality=88); print("OK", len(ims), "stories", out)


if __name__ == "__main__":
    main()
