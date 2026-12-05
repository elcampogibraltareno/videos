"""Identidad de El Campogibraltareño: colores, fuentes convertidas a trazos y piezas comunes."""
import io, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

AQUI = os.path.dirname(os.path.abspath(__file__))
G, S, T, K, W, GD = "#00797E", "#F4E7CF", "#2FD3C7", "#151515", "#FFFFFF", "#005A5E"
ANDALUCIA = "#0B8A3E"
FUENTES = {k: f"{AQUI}/fuentes/{k}.woff2" for k in ("dmserif", "bebas", "jost4", "jost5", "jost7")}
_cache = {}


def _load(key):
    if key not in _cache:
        tt = TTFont(FUENTES[key]); buf = io.BytesIO(); tt.flavor = None; tt.save(buf)
        font = hb.Font(hb.Face(buf.getvalue()))
        _cache[key] = (tt, font, tt["head"].unitsPerEm)
    return _cache[key]


def _shape(key, text, track=0):
    tt, font, _ = _load(key)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": False})
    order = tt.getGlyphOrder(); x = 0; out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0 and not text.isspace():
            raise ValueError(f"Carácter sin glifo en {key}: {text!r}")
        out.append((order[info.codepoint], x + pos.x_offset, pos.y_offset)); x += pos.x_advance + track
    return out, x - track


def text_bbox(key, text, size, track=0):
    tt, _, upem = _load(key); s = size / upem; gs = tt.getGlyphSet()
    xmin = ymin = 1e9; xmax = ymax = -1e9
    for g, x, yo in _shape(key, text, track)[0]:
        bp = BoundsPen(gs); gs[g].draw(bp); b = bp.bounds
        if not b: continue
        xmin = min(xmin, (x + b[0]) * s); xmax = max(xmax, (x + b[2]) * s)
        ymin = min(ymin, (b[1] + yo) * s); ymax = max(ymax, (b[3] + yo) * s)
    return xmin, ymin, xmax, ymax


def text_paths(key, text, size, x0, base, track=0):
    tt, _, upem = _load(key); s = size / upem; gs = tt.getGlyphSet(); d = []
    for g, x, yo in _shape(key, text, track)[0]:
        pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, base - yo * s))); d.append(pen.getCommands())
    return " ".join(d)


def ancho(font, text, size, track=0):
    x0, _, x1, _ = text_bbox(font, text, size, track); return x1 - x0


def line(font, text, size, y_base, fill, x_center=540, track=0, align="center", x_left=84):
    """Una línea de texto como trazo. Devuelve (svg, caja) con la caja en coordenadas de pantalla."""
    x0, y0, x1, y1 = text_bbox(font, text, size, track)
    x = x_center - (x0 + x1) / 2 if align == "center" else x_left - x0
    return f'<path d="{text_paths(font, text, size, x, y_base, track)}" fill="{fill}"/>', (x + x0, y_base - y1, x + x1, y_base - y0)


def block(font, lines, size, y_top, fill, lh=1.12, track=0, **kw):
    out = ""; y = y_top + text_bbox(font, "H", size)[3]
    for t in lines:
        out += line(font, t, size, y, fill, track=track, **kw)[0]; y += size * lh
    return out, y - size * lh


CORTAS = {"a", "al", "de", "del", "el", "la", "las", "los", "en", "y", "e", "o", "u", "un", "una", "con", "por", "para", "que", "su", "sus", "se", "lo", "sin"}


def partir(font, text, size, max_w, track=0):
    """Reparte un texto en el mínimo de líneas que quepan en max_w, equilibradas y sin dejar
    artículos o preposiciones al final de línea ni palabras sueltas."""
    import itertools
    words = text.split()
    if not words: return []
    if ancho(font, text, size, track) <= max_w: return [text]
    for n in range(2, min(len(words), 6) + 1):
        best = None
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            idx = (0,) + cuts + (len(words),)
            ls = [" ".join(words[idx[i]:idx[i + 1]]) for i in range(n)]
            ws = [ancho(font, l, size, track) for l in ls]
            if max(ws) > max_w: continue
            pen = max(ws) - min(ws)
            pen += sum(400 for l in ls[:-1] if l.split()[-1].lower() in CORTAS)
            pen += 300 if len(ls[-1].split()) == 1 and len(words) > 3 else 0
            if best is None or pen < best[0]: best = (pen, ls)
        if best: return best[1]
    raise ValueError(f"No cabe el texto: {text!r}")


def pill(text, cx, cy, fg, bg, size=44, padx=34, pady=18, track=60):
    x0, y0, x1, y1 = text_bbox("bebas", text, size, track)
    w = x1 - x0 + padx * 2; h = y1 - y0 + pady * 2
    p, _ = line("bebas", text, size, cy + (y1 - y0) / 2, fg, x_center=cx, track=track)
    return f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{bg}"/>' + p


def boxed(text, size, y_base, fg, bg, padx=26, pady=16, font="bebas", track=0):
    p, (x0, y0, x1, y1) = line(font, text, size, y_base, fg, track=track)
    return f'<rect x="{x0-padx:.1f}" y="{y0-pady:.1f}" width="{x1-x0+2*padx:.1f}" height="{y1-y0+2*pady:.1f}" fill="{bg}"/>' + p


_AV = open(f"{AQUI}/marca/marca_de_agua_blanca.svg").read().split(">", 1)[1].rsplit("</svg>", 1)[0]


def mark(fg, x, y, size):
    """C con tilde (marca de agua); coordenadas originales en 1080."""
    return f'<g transform="translate({x},{y}) scale({size/1080})">{_AV.replace("#FFFFFF", fg)}</g>'


def chrome(fg, Wd=1080):
    """Cabecera de los reels: nombre arriba a la izquierda y C con tilde arriba a la derecha."""
    p, _ = line("dmserif", "El Campogibraltareño", 34, 120, fg, align="left", x_left=84)
    return p + mark(fg, Wd - 84 - 104, 62, 104)
