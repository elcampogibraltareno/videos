"""Genera la locución de cada guion nuevo en audio/<id>/, un mp3 por frase (voz_NN.mp3).

Guion nuevo: {"locutor": "narrador" | "narradora" | "profunda", "frases": [...]}
Usa Gemini TTS (una sola petición por guion) y corta el audio por las pausas entre frases.
Si Gemini falla o el corte no cuadra, usa la voz de respaldo (edge-tts, Álvaro) frase a frase,
y lo deja escrito en audio/<id>/motor.txt.
Guion antiguo ({"voces": [...], "frases": [...]}) sigue funcionando con edge-tts.
"""
import json, glob, os, subprocess, base64, urllib.request
import numpy as np

CFG = json.load(open("sistema/voces.json", encoding="utf-8"))
SR = 24000


def gemini(texto, loc):
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key: raise RuntimeError("sin GEMINI_API_KEY")
    body = {"contents": [{"parts": [{"text": loc["direccion"] + CFG["pausa"] + "\n\n" + texto}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": loc["voz"]}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{CFG['modelo']}:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    r = json.loads(urllib.request.urlopen(req, timeout=240).read())
    return np.frombuffer(base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]), dtype=np.int16)


def cortar(pcm, frases):
    """Corta por las n-1 pausas más largas y comprueba que cada trozo cuadra con la longitud de su frase."""
    n = len(frases); x = pcm.astype(np.float32) / 32768; hop = int(SR * 0.02)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(rms); thr = db.max() - 38
    sil = db < thr; gaps = []; i = 0
    voz = np.where(~sil)[0]
    if len(voz) == 0: raise RuntimeError("audio vacío")
    ini, fin = voz[0], voz[-1]
    i = ini
    while i < fin:
        if sil[i]:
            j = i
            while j < fin and sil[j]: j += 1
            gaps.append((j - i, i, j)); i = j
        else: i += 1
    if len(gaps) < n - 1: raise RuntimeError(f"pocas pausas ({len(gaps)}) para {n} frases")
    # Elige las pausas que mejor reparten el audio según la longitud de cada frase (y prefiere pausas largas)
    import itertools, math
    cand = sorted([g for g in gaps if g[0] * 0.02 >= 0.18], key=lambda g: g[1])
    if len(cand) < n - 1: cand = sorted(gaps, key=lambda g: g[1])
    cand = sorted(sorted(cand, reverse=True)[:max(n + 6, n - 1)], key=lambda g: g[1])
    chars = np.array([len(f) for f in frases], dtype=float); total = (fin - ini) * 0.02
    mejor = None
    for comb in itertools.combinations(cand, n - 1):
        cortes = [ini] + [(a + b) // 2 for _, a, b in comb] + [fin]
        durs = np.diff(cortes) * 0.02; esp = total * chars / chars.sum()
        coste = float(np.sum(np.log(durs / esp) ** 2)) - 0.6 * sum(g[0] * 0.02 for g in comb)
        if mejor is None or coste < mejor[0]: mejor = (coste, comb)
    elegidas = list(mejor[1])
    lim = [ini] + [((a + b) // 2) for _, a, b in elegidas] + [fin + 1]
    trozos = [pcm[lim[k] * hop:lim[k + 1] * hop] for k in range(n)]
    dur = np.array([len(t) / SR for t in trozos]); chars = np.array([len(f) for f in frases])
    ratio = (dur / dur.sum()) / (chars / chars.sum())
    if ratio.min() < 0.45 or ratio.max() > 2.2: raise RuntimeError(f"el corte no cuadra con las frases: {np.round(ratio, 2)}")
    return trozos


_modelo_asr = None


def transcribir(pcm):
    """Transcribe con faster-whisper (CPU) y devuelve texto y palabras con tiempos."""
    global _modelo_asr
    from faster_whisper import WhisperModel
    if _modelo_asr is None: _modelo_asr = WhisperModel("small", device="cpu", compute_type="int8")
    x = pcm.astype(np.float32) / 32768
    import scipy.signal as ss
    x16 = ss.resample_poly(x, 2, 3).astype(np.float32)  # 24 kHz -> 16 kHz
    segs, _ = _modelo_asr.transcribe(x16, language="es", word_timestamps=True, beam_size=5)
    pal = [{"p": w.word.strip(), "ini": round(w.start, 3), "fin": round(w.end, 3)} for sg in segs for w in sg.words]
    return " ".join(w["p"] for w in pal), pal


def normal(t):
    import unicodedata, re
    t = unicodedata.normalize("NFKD", t.lower()); t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9ñ ]+", " ", t).split()


def numeros_a_letras(t):
    import re
    try:
        from num2words import num2words
    except ImportError:
        return t
    t = re.sub(r"(\d)[ .](?=\d{3}\b)", r"\1", t)
    return re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="es"), t)


def parecido(guion, oido):
    import difflib
    oido = numeros_a_letras(oido)
    return difflib.SequenceMatcher(None, normal(guion), normal(oido)).ratio()


def guardar(pcm, f):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-b:a", "160k", f], input=pcm.tobytes())
    if p.returncode: raise RuntimeError("ffmpeg")


def edge(texto, f, v):
    subprocess.run(["edge-tts", "--voice", v["voz"], f"--rate={v.get('rate', '+0%')}", f"--pitch={v.get('pitch', '+0Hz')}",
                    "--text", texto, "--write-media", f], check=True)


for g in sorted(glob.glob("guiones/*.json")):
    gid = os.path.splitext(os.path.basename(g))[0]; out = f"audio/{gid}"
    if os.path.isdir(out): continue
    os.makedirs(out); d = json.load(open(g, encoding="utf-8"))
    if "voces" in d:  # formato antiguo
        for v in d["voces"]:
            for i, s in enumerate(d["frases"]): edge(s, f"{out}/{v['nombre']}_{i:02d}.mp3", v)
        open(f"{out}/motor.txt", "w").write("edge-tts (guion antiguo)\n"); continue
    loc = CFG["locutores"][d.get("locutor", "narrador")]; frases = d["frases"]
    try:
        ok = False
        for intento in range(2):
            pcm = gemini("\n".join(frases), loc)
            oido, pal = transcribir(pcm); sim = parecido(" ".join(frases), oido)
            print(f"{gid} intento {intento + 1}: parecido con el guion {sim:.2f}")
            if sim >= 0.85: ok = True; break
        if not ok: raise RuntimeError(f"la locución no coincide con el guion (parecido {sim:.2f}): {oido[:200]}")
        trozos = cortar(pcm, frases)
        for i, t in enumerate(trozos): guardar(t, f"{out}/voz_{i:02d}.mp3")
        json.dump({"parecido": round(sim, 3), "transcripcion": oido, "palabras": pal}, open(f"{out}/comprobacion.json", "w"), ensure_ascii=False, indent=1)
        motor = f"gemini {CFG['modelo']} {loc['voz']} (comprobado: parecido {sim:.2f})"
    except Exception as e:
        for f in glob.glob(f"{out}/*.mp3"): os.remove(f)
        for i, s in enumerate(frases): edge(s, f"{out}/voz_{i:02d}.mp3", CFG["respaldo"])
        motor = f"respaldo edge-tts {CFG['respaldo']['voz']} (Gemini falló: {e})"
    open(f"{out}/motor.txt", "w").write(motor + "\n"); print(gid, motor)
