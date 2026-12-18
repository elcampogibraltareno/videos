"""Hoja de contactos de un pedido de medios para elegir fotos: python3 sistema/hoja.py medios/<pedido>"""
import sys, os, json, glob
from PIL import Image, ImageDraw
d = sys.argv[1].rstrip("/"); cred = {c["archivo"]: c for c in json.load(open(f"{d}/creditos.json", encoding="utf-8"))}
fs = sorted(f for f in glob.glob(f"{d}/*") if f.lower().endswith((".jpg", ".jpeg", ".png", ".mp4")))
W_, H_, C = 360, 270, 6
sheet = Image.new("RGB", (W_ * C, (H_ + 44) * ((len(fs) + C - 1) // C)), "white"); dr = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    if f.endswith(".mp4"):
        os.system(f'ffmpeg -loglevel error -y -ss 1 -i "{f}" -frames:v 1 /tmp/_h.jpg'); im = Image.open("/tmp/_h.jpg")
    else:
        try: im = Image.open(f)
        except Exception: continue
    w, h = im.size; im = im.convert("RGB"); im.thumbnail((W_ - 6, H_)); x, y = (i % C) * W_, (i // C) * (H_ + 44)
    sheet.paste(im, (x, y)); c = cred.get(os.path.basename(f), {})
    dr.text((x + 2, y + H_ + 2), f"{os.path.basename(f)[:44]} {w}x{h}", fill="black")
    dr.text((x + 2, y + H_ + 18), (c.get("titulo", "") or "")[5:55] + " | " + c.get("licencia", ""), fill="gray")
sheet.save(f"/tmp/hoja_{os.path.basename(d)}.jpg", quality=85); print(f"/tmp/hoja_{os.path.basename(d)}.jpg")
