"""Tiempo y avisos de AEMET para el Campo de Gibraltar -> radar/tiempo/<fecha>.json (lo usa la tarea diaria)."""
import json, os, urllib.request, datetime, tarfile, io, re
KEY = os.environ.get("AEMET_API_KEY", "")
MUNI = {"Algeciras": "11004", "La Línea": "11022", "San Roque": "11033", "Los Barrios": "11008",
        "Tarifa": "11035", "Castellar": "11013", "Jimena": "11021"}
DIR = {"N": "norte", "NE": "noreste", "E": "levante (este)", "SE": "sureste", "S": "sur", "SO": "suroeste", "O": "poniente (oeste)", "NO": "noroeste", "C": "calma"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"api_key": KEY, "accept": "application/json"})
    b = urllib.request.urlopen(req, timeout=60).read()
    return b if raw else json.loads(b.decode("latin-1"))


def aemet(path, raw=False):
    meta = get("https://opendata.aemet.es/opendata/api" + path)
    if meta.get("estado") != 200: raise RuntimeError(meta)
    return get(meta["datos"], raw)


hoy = datetime.datetime.utcnow() + datetime.timedelta(hours=1)
out = {"fecha": hoy.strftime("%Y-%m-%d"), "municipios": {}, "avisos": [], "resumen": []}
if not KEY: raise SystemExit("Falta AEMET_API_KEY")
for nom, cod in MUNI.items():
    try:
        d = aemet(f"/prediccion/especifica/municipio/diaria/{cod}")[0]["prediccion"]["dia"]
        dias = []
        for dd in d[:3]:
            vientos = [v for v in dd.get("viento", []) if v.get("direccion")]
            vmax = max(vientos, key=lambda v: int(v.get("velocidad") or 0)) if vientos else {}
            dias.append({"fecha": dd["fecha"][:10], "tmax": dd["temperatura"]["maxima"], "tmin": dd["temperatura"]["minima"],
                         "cielo": next((e["descripcion"] for e in dd.get("estadoCielo", []) if e.get("descripcion")), ""),
                         "lluvia_prob": max([int(p.get("value") or 0) for p in dd.get("probPrecipitacion", [])] or [0]),
                         "viento": DIR.get(vmax.get("direccion"), vmax.get("direccion", "")), "viento_kmh": int(vmax.get("velocidad") or 0),
                         "rachas_kmh": max([int(r.get("value") or 0) for r in dd.get("rachaMax", []) if str(r.get("value", "")).isdigit()] or [0])})
        out["municipios"][nom] = dias
    except Exception as e:
        out["municipios"][nom] = {"error": str(e)[:200]}
# Avisos meteorológicos de Andalucía (área 61): nos quedamos con los de la provincia de Cádiz
try:
    tar = tarfile.open(fileobj=io.BytesIO(aemet("/avisos_cap/ultimoelaborado/area/61", raw=True)))
    for m in tar.getmembers():
        x = tar.extractfile(m).read().decode("utf-8", "ignore")
        for info in re.findall(r"<info>(.*?)</info>", x, re.S):
            if "<language>es-ES</language>" not in info: continue
            area = " ".join(re.findall(r"<areaDesc>(.*?)</areaDesc>", info))
            if not re.search(r"Estrecho|Litoral gaditano", area, re.I): continue
            ev = re.search(r"<event>(.*?)</event>", info)
            if ev and "verde" in ev.group(1).lower(): continue
            hd = re.search(r"<headline>(.*?)</headline>", info)
            ini = re.search(r"<onset>(.*?)</onset>", info); fin = re.search(r"<expires>(.*?)</expires>", info)
            out["avisos"].append({"evento": ev and ev.group(1), "titular": hd and hd.group(1), "zona": area, "inicio": ini and ini.group(1), "fin": fin and fin.group(1)})
except Exception as e:
    out["avisos_error"] = str(e)[:200]
# Resumen de señales útiles para temas
t = out["municipios"].get("Tarifa")
h = next((x for x in t if x.get("fecha") == out["fecha"]), None) if isinstance(t, list) else None
if h:
    if "levante" in h["viento"] and (h["viento_kmh"] >= 30 or h["rachas_kmh"] >= 50): out["resumen"].append(f"Levante fuerte en Tarifa hoy ({h['viento_kmh']} km/h, rachas de {h['rachas_kmh']})")
    if "poniente" in h["viento"] and h["rachas_kmh"] >= 50: out["resumen"].append(f"Poniente fuerte en Tarifa hoy (rachas de {h['rachas_kmh']} km/h)")
for nom, dias in out["municipios"].items():
    hh = next((x for x in dias if x.get("fecha") == out["fecha"]), None) if isinstance(dias, list) else None
    if hh and hh["lluvia_prob"] >= 70: out["resumen"].append(f"Lluvia probable hoy en {nom} ({hh['lluvia_prob']} %)"); break
if out["avisos"]: out["resumen"].append(f"Avisos de AEMET en el Estrecho o el litoral: " + "; ".join(sorted(set(a["evento"] or "" for a in out["avisos"]))))
os.makedirs("radar/tiempo", exist_ok=True)
json.dump(out, open(f"radar/tiempo/{out['fecha']}.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out["resumen"], ensure_ascii=False), len(out["avisos"]))
