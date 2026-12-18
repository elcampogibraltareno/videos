"""Tendencias: Shorts más vistos de los últimos 7 días sobre el Campo, Cádiz y Andalucía -> radar/youtube/<fecha>.json"""
import json, os, urllib.request, urllib.parse, datetime
KEY = os.environ.get("YOUTUBE_API_KEY", "")
if not KEY: raise SystemExit("Falta YOUTUBE_API_KEY")
BUSQUEDAS = ["Campo de Gibraltar", "Algeciras", "La Línea de la Concepción", "Tarifa Cádiz", "Gibraltar", "Estrecho de Gibraltar",
             "Cádiz curiosidades", "Andalucía curiosidades", "pueblos de Cádiz", "sabías que España", "historia de Andalucía"]
def get(path, **p):
    p["key"] = KEY
    return json.loads(urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/{path}?{urllib.parse.urlencode(p)}", timeout=60).read())
hoy = datetime.datetime.utcnow(); desde = (hoy - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
ids = {}
for q in BUSQUEDAS:
    try:
        r = get("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount", publishedAfter=desde,
                regionCode="ES", relevanceLanguage="es", maxResults=10)
        for it in r.get("items", []): ids.setdefault(it["id"]["videoId"], q)
    except Exception as e: print(q, e)
vids = []
lst = list(ids)
for i in range(0, len(lst), 50):
    r = get("videos", part="snippet,statistics,contentDetails", id=",".join(lst[i:i + 50]))
    for v in r.get("items", []):
        st = v.get("statistics", {}); sn = v["snippet"]
        lang = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()
        if lang and not lang.startswith(("es", "en")): continue
        vids.append({"titulo": v["snippet"]["title"], "canal": v["snippet"]["channelTitle"], "publicado": v["snippet"]["publishedAt"][:10],
                     "vistas": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comentarios": int(st.get("commentCount", 0)),
                     "duracion": v["contentDetails"]["duration"], "busqueda": ids[v["id"]], "idioma": lang, "url": f"https://youtube.com/shorts/{v['id']}"})
vids.sort(key=lambda x: -x["vistas"])
os.makedirs("radar/youtube", exist_ok=True)
f = f"radar/youtube/{hoy.strftime('%Y-%m-%d')}.json"
json.dump({"fecha": hoy.strftime("%Y-%m-%d"), "desde": desde[:10], "videos": vids[:60]}, open(f, "w"), ensure_ascii=False, indent=1)
print(f, len(vids)); [print(v["vistas"], v["titulo"][:80]) for v in vids[:10]]
