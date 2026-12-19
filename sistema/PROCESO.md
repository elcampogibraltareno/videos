# Proceso diario de El Campogibraltareño

Cuenta de redes independiente sobre el Campo de Gibraltar (Algeciras, La Línea, San Roque, Los Barrios,
Tarifa, Castellar, Jimena, San Martín del Tesorillo y Gibraltar). No es un medio de noticias y no tiene
nada que ver con Campo Gibraltar 24 Horas. Funciona sola: nadie revisa lo que sale, así que cada pieza
tiene que salir bien a la primera o no salir.

Cada día: **1 reel, 1 carrusel y las stories que toquen (mínimo 3)** (desde el 23-dic-2026 el post es siempre un carrusel). Reel y carrusel
de temas distintos (pueden darse la mano en fechas señaladas).

> **PAUSA 19–22 de diciembre de 2026 (decidido por Javi).** Esos cuatro días NO se crean reels ni carruseles:
> ya están programadas en Metricool las piezas del 10 al 17 que no salieron por el límite de la cuenta (2 reels y
> 2 posts al día, a las 10:00, 12:00, 18:00 y 20:00). **Las stories sí se hacen** (decidido por Javi el 18-dic):
> si la fecha de hoy (Europe/Madrid) está entre el 2026-12-19 y el 2026-12-22, ambos incluidos, haz solo las
> stories del día (apartado 4, Stories, y apartado 6 para publicarlas a las 09:00). El `adelanto` anuncia el
> primer reel programado de hoy (búscalo con `getScheduledPosts`, usa su portada si está en `publicar/` o un
> fotograma del vídeo, y su hora). No hay juego de domingo en la pausa. Añade al registro
> `{"fecha": "<hoy>", "estado": "pausa: se publican atrasados del 10-17; stories hechas"}`, commit y push, y termina.
> El **23 de diciembre** se retoma el proceso normal sin que nadie tenga que decir nada.

## 0. Preparación

- Repo en `/home/claude/campogibraltareno` (si no está: `add_repo fj-media/campogibraltareno` con acceso push y clonar).
  `git pull`. Dependencias: `pip install --break-system-packages cairosvg fonttools uharfbuzz pillow numpy`, y ffmpeg.
- Lee `registro/publicados.json` para no repetir temas, lugares ni enfoques de las últimas semanas.
- Fecha y hora en Europe/Madrid.

## 1. Elegir los dos temas

**Mira primero el radar:** `radar/tiempo/<hoy>.json` (lo genera cada mañana radar.yml con AEMET): previsión de
los municipios del Campo y avisos del Estrecho y el litoral. Si hay levante o poniente fuerte, temporal, calor
o frío fuera de lo normal, es un tema de hoy con mucho tirón («hoy toca levante»). Si no existe el archivo,
lánzalo con `gh api -X POST repos/fj-media/campogibraltareno/actions/workflows/radar.yml/dispatches -f ref=main`.

**Y el radar de tendencias:** `radar/youtube/<último lunes>.json` (radar-youtube.yml, cada lunes) lista los Shorts
más vistos de la semana sobre el Campo, el Estrecho, Gibraltar, Cádiz y Andalucía. No es para copiar: sirve para
ver qué temas y ganchos están funcionando y hacer nuestra versión, mejor y verificada. Si un tema del Campo
arrasa en otro idioma o en otra cuenta, es candidato claro.

Orden de preferencia:
1. Fecha señalada de hoy o de los próximos días (festivos, Día de Andalucía, Navidad, Semana Santa, ferias
   y fiestas patronales de los municipios del Campo, romerías, Carnaval, Todos los Santos, efemérides locales).
2. Agenda de ocio del fin de semana o del puente, si se puede verificar en fuentes oficiales.
3. Temporada: qué toca ver, comer o hacer en el Campo en esta época.
4. Curiosidades, rincones, historia, gente, habla y tradiciones de siempre.
El quiz, solo como comodín si no hay nada mejor.

**Mandan el calendario y la temporada (indicación de Javi).** La cuenta tiene que sonar a la época del año,
no a una guía de monumentos atemporal. Regla: **cuando haya una temporada o fiesta en curso, al menos una de
las dos piezas del día va de ella**, y si se puede, las dos.
- **Excepción decidida por Javi: el 23 de diciembre de 2026 va de temas generales (no Navidad); la Navidad
  empieza el 24.** El reel del 23 ya está programado en Metricool para las 10:00 en las cuatro redes (el puente entre Europa y
  África; ids 475085252, 475085262, 475085275): ese día haz solo el post, de tema general y que no repita el
  Estrecho, a una hora de tarde-noche, y apúntalo en el registro. Ese día también están programados en Instagram y
  Facebook los que fallaron el 19-dic por la desconexión de Meta: reel de la duna de Bolonia a las 13:00 (id 475788162)
  y post del Fuerte de Santa Bárbara de La Línea a las 15:00 (ids 475788173, 475788186). Con eso el 23 ya tiene
  2 reels: tu post del día es el segundo post (límite de 2 y 2), va después de las 15:00 y no repite Bolonia,
  Tarifa ni La Línea.
- Navidad (del 24 de diciembre al 6 de enero): belenes (municipales, vivientes, de hermandades), zambombas y
  villancicos, dulces de estas fechas en el Campo, Nochebuena, Nochevieja, Inocentes, cabalgatas y Reyes,
  alumbrados, cómo se vive la Navidad en Gibraltar, tradiciones de los pueblos.
- Después: Carnaval, Día de Andalucía (28-F), Semana Santa, Cruces de Mayo, romerías, ferias de cada
  municipio, San Juan, verano y playas, Virgen del Carmen, otoño en Los Alcornocales, Todos los Santos.
- Si no hay un evento con fecha y hora verificables en web oficial, se hace igualmente una pieza de
  **tradición o costumbre** de la temporada (qué es, de dónde viene, cómo se vive aquí) sin dar fechas ni
  horarios. «No encontré agenda oficial» ya no es motivo para irse a un tema atemporal.
- Rincones, historia y curiosidades atemporales: solo para la otra pieza del día o cuando no haya temporada.

Prohibido: política, sucesos, tribunales, polémicas, noticias. Nada que critique o ridiculice a nadie.
Para toda la familia. Sin fotos de personas reconocibles como protagonistas, ni menores.

Busca con WebSearch. **Cada dato que salga en pantalla o en el copy necesita al menos una fuente fiable**
(Junta de Andalucía, ayuntamientos, Diputación, BOE, museos, Wikipedia contrastada con otra fuente).
Si un dato no se confirma, fuera. Fechas y horarios de eventos solo desde webs oficiales.

Gancho de reel: tiene que funcionar en el primer fotograma y en el primer segundo. Una frase que sorprenda o
reconozca al de aquí, sin mentir (ejemplos: «Esto no es el Caribe», «Este pueblo vive dentro de un castillo»,
«Si eres de aquí, has dicho esto mil veces»).

### Reel semanal del domingo: el juego

Todos los domingos (si no pasa algo más importante; entonces se mueve al lunes) el reel es un juego. Busca
retención: que la gente se quede hasta el final para ver la respuesta y la escriba en comentarios. Hay tres juegos
y van en un ciclo de cuatro semanas (apunta cuál tocó en el registro, `"juego"`):
**semana 1 ¿Dónde está esto? → semana 2 Verdad o mito → semana 3 ¿Dónde está esto? → semana 4 El quiz → vuelta a empezar.**
1. **¿Dónde está esto?** (el principal): se abre con un detalle muy cerrado de un sitio del Campo (una reja, una
   torre, una roca, un letrero antiguo) y se va abriendo poco a poco en 3–4 planos cada vez más amplios (recortes
   de la misma foto o fotos del mismo sitio), con pistas habladas («está en un pueblo blanco», «tiene más de 700
   años»...) y una cuenta atrás de 3 segundos. La revelación, al final, con el plano entero y el nombre en grande.
   Gancho: «Solo los del Campo aciertan esto». Cierre: «¿Lo has acertado? Dínoslo en comentarios».
2. **Verdad o mito**: tres afirmaciones sobre el Campo, una a una («¿verdad o mito?» en pantalla, 2 s de pausa) y
   la respuesta con su explicación tras cada una. Todas verificadas en fuente fiable.
3. **El quiz**: tres preguntas con tres opciones cada una y la respuesta tras una pausa corta. Nunca de política
   ni sucesos.
Mismo cuidado de siempre: datos verificados, fotos sin errores de lugar (comprueba que el sitio es el que dices),
sin subtítulos y con la estética de la marca.

## 2. Guion y voz (GitHub Actions: voz.yml)

`guiones/<AAAA-MM-DD>-<slug>.json`:
```json
{"locutor": "narrador", "frases": ["Frase corta uno.", "Frase dos.", "..."]}
```
- **Locutor** (voces de Gemini TTS elegidas por Javi, configuradas en `sistema/voces.json`):
  `narrador` (Orus) por defecto y `narradora` (Erinome) para alternar, más o menos un reel de cada tres
  (Javi se queda con estas dos). Apunta en el registro qué locutor se usó.
- `sistema/voz.py` (lo lanza voz.yml) hace una sola petición a Gemini por guion y corta el audio por las pausas
  en `audio/<id>/voz_NN.mp3`. Si Gemini falla, usa Álvaro (edge-tts) automáticamente; mira `audio/<id>/motor.txt`
  y apunta en el registro qué motor salió. Cada locución de Gemini se **transcribe automáticamente** (faster-whisper)
  y se compara con el guion: si no coincide (parecido < 0,85) se repite una vez y, si sigue mal, sale Álvaro.
  La transcripción con el tiempo exacto de cada palabra queda en `audio/<id>/comprobacion.json`. El plan gratuito da unas 10 peticiones al día: no relances la voz
  más de dos veces por guion.
- 6–10 frases cortas, 20–35 s en total. Una idea por frase. Cifras y siglas en letras
  («treinta metros», «mil ochocientos ocho»). Nada de paréntesis ni abreviaturas.
- Cierre que invite a guardar, comentar o seguir («Guárdalo, que luego se te olvida», «¿Cuál te falta?»).
- `git add guiones && git commit && git pull --rebase && git push`. En unos 60 s aparecen los mp3 en
  `audio/<id>/` (haz `git pull` hasta que estén).

## 3. Fotos, vídeos y música (GitHub Actions: medios.yml)

La red del entorno no llega a Wikimedia: los medios se piden con un JSON en `pedidos/` y Actions los baja a `medios/<pedido>/`.
1. Búsqueda: `pedidos/<fecha>-<slug>.json` con
   `{"commons":[{"tag":"castellar","q":"Castellar de la Frontera castillo","n":8}], "commons_videos":[...]}`.
   Tras el push, `git pull` y `python3 sistema/hoja.py medios/<pedido>` → mira la hoja con Read.
2. Elige solo fotos que **muestren de verdad el lugar del que se habla** (comprueba el título del archivo).
   Nada de fotos de otro sitio presentadas como de aquí. Nada de mapas, carteles o fotos con personas en primer plano.
   Los vídeos de Commons casi nunca sirven (la búsqueda trae cosas de otros países): úsalos solo si el título
   confirma el lugar.
   **Pixabay** (fotos y vídeos HD, licencia sin obligación de crédito): `"pixabay_videos"` y `"pixabay_fotos"` con
   `{"tag":..., "q":..., "n":..., "seg":...}`. Busca con el nombre del sitio y comprueba en `creditos.json` las
   etiquetas y la URL de cada archivo: «tarifa» también trae tarifas de precios y «Bolonia» trae Cádiz capital.
   Un vídeo solo se usa si muestra de verdad el sitio del que se habla, o si es ambiente que no engaña (mar,
   cielo, luces). Prioriza vídeo real sobre foto cuando lo haya: da mucha más vida al reel.
   **Openverse** (sin clave; reúne fotos con licencia libre de Flickr, Wikimedia y otros): `"openverse"` con
   `{"tag":..., "q":..., "n":...}`. Suele traer más fotos de la zona que Commons; los créditos van en `creditos.json`.
   **Europeana** (fotos y documentos históricos con licencia abierta): `"europeana"` con `{"tag":..., "q":..., "n":...}`.
   Fotos antiguas reales del Campo (por ejemplo, Tarifa en los años 70 y 80, cartas náuticas de la bahía). Ideal para
   «Así era…». Comprueba el año y el lugar en `creditos.json` y dilo en pantalla tal cual, sin inventar fechas.
   **Freesound** (efectos y ambientes CC0: olas, viento, campanas, gaviotas, zambomba…): `"freesound"` con
   `{"tag":..., "q": "en inglés", "n":...}`. Para el diseño sonoro del reel; CC0 no lleva crédito.
3. Alta resolución de las elegidas: `{"commons_titulos":[{"nombre":"x.jpg","titulo":"File:..."}]}` (bajan a 3600 px).
4. Música: elige de `sistema/musica.json` (ya descargada en `medios/musica/`; si falta, `pedidos/musica.json`).
   No repitas el tema de los últimos 3 reels (mira el registro). Alegre para planes y rincones; tranquila para
   historia y efemérides.

## 4. Montaje

Reel: `piezas/<fecha>/reel.json` (formato en la cabecera de `sistema/reel.py`). Escenas: `gancho`, `lugar`,
`dato`, `texto`, `cierre`. Una escena por frase o por par de frases.
- **Ritmo (estilo «no parar»):** en las escenas de más de 3 segundos usa `"fotos": [a, b]` (y `"focos"`) en vez de
  `"foto"`, para que cambie el plano cada 2–3 s. Nunca una pantalla quieta: zoom, paneo y fundidos cortos ya
  van incluidos, igual que un whoosh suave en cada cambio de escena.
- **Sin subtítulos** (decisión de Javi: chocan con los rótulos). El código existe pero está apagado por defecto.
1. `python3 sistema/reel.py piezas/<fecha>/reel.json --stills` → abre `salida/<id>/revision.png` con Read y,
   si hay dudas, los `still_*.png` a tamaño real.
   Comprueba: texto legible y dentro de pantalla, nada tapado por la cabecera, la foto corresponde a lo que se
   dice, sin solapes, sin glifos raros, gancho potente en el fotograma 0.
2. Corrige y repite hasta que esté bien. Luego `python3 sistema/reel.py piezas/<fecha>/reel.json`.
   El script se para si la mezcla queda fuera de rango; ajusta `musica_vol` (0.5–0.9).
3. Revisa `salida/<id>/reel_info.json`: duración 15–60 s, LUFS cerca de −14.

**Carrusel** (sustituye al post desde el 23-dic): `piezas/<fecha>/carrusel.json` (formato en `sistema/carrusel.py`),
5–8 láminas: portada con foto potente y titular (sin marca), láminas de foto con número, título y 2–3 líneas, alguna
lámina de dato si hay cifra buena, y cierre de «guárdalo / síguenos». Fotos reales del sitio, como en el reel.
`python3 sistema/carrusel.py piezas/<fecha>/carrusel.json` y revisa `revision_carrusel.jpg` y cada lámina con Read.
Formatos de carrusel que funcionan: rankings («5 sitios…»), guías («cómo ver…»), «así era / así es», historia contada
en láminas, datos curiosos. Que cada lámina deje ganas de pasar a la siguiente.
(`sistema/post.py` sigue disponible para un post de imagen única si algún día hace falta.)

**Stories** (sin número fijo; mínimo tiempo + adelanto + síguenos): `piezas/<fecha>/historias.json` con
`{"id": "<fecha>-historias", "fecha": "<fecha>", "stories": [ {...}, {...} ]}` en este orden (tipos y campos en
`sistema/historias.py`):
1. **`alerta`** — solo si hay aviso amarillo, naranja o rojo de AEMET **en vigor hoy** para el Estrecho o el litoral
   gaditano (`radar/tiempo/<hoy>.json`: mira `inicio` y `fin`; un aviso que empieza mañana NO es de hoy), o una
   alerta oficial que afecte al Campo. Siempre **la primera y en grande**, con el horario si no es todo el día.
   Los avisos que empiezan de madrugada los anuncia la noche anterior la tarea «Freno El Campogibraltareño».
   Título claro, qué hacer con sentido común (sin inventar instrucciones oficiales) y la fuente.
2. **`tiempo`** — todos los días.
3. **`adelanto`** — todos los días: portada de la pieza con más tirón del día (normalmente el reel), con su hora
   («Hoy a las 19:00, en el perfil»).
4. **`agenda`** — solo si hay planes de verdad interesantes y verificados en webs oficiales (ayuntamientos,
   Mancomunidad, Junta, organizadores): Navidad, Carnaval, Semana Santa, ferias, conciertos, rutas... Hora, qué y
   dónde; máximo 4. Si no hay nada bueno o no se puede verificar, no hay agenda.
5. **`efemeride`** — solo si hoy hay una efeméride del Campo **buena o curiosa** y verificada en fuente fiable
   (año, qué pasó, una línea de contexto). Nada de política ni sucesos. Si es floja o dudosa, no sale.
6. **Semanales, siempre el mismo día** (si ese día pasa algo más importante, se mueven al siguiente):
   - **Miércoles: `palabra`** — Palabra del Campo: una palabra o expresión de aquí (habla del Campo, llanito),
     con categoría, significado y un ejemplo natural. Solo palabras documentadas; no inventar etimologías.
   - **Domingo: el reel del juego** (ver «Reel semanal del domingo» en el apartado 1); ese día el `adelanto` lo
     anuncia («¿Sabrás dónde es? Hoy a las 20:00»). Los tipos de story `pregunta`/`respuesta` y `adivina`/`revela`
     quedan disponibles para días sin otra cosa, pero no son fijos.
7. **Temporada de playa — manda Algeciras**: empieza el día que el Ayuntamiento de Algeciras abra oficialmente la
   temporada de baños (desde el 1 de mayo, busca cada día el anuncio en algeciras.es o en la Delegación de Playas;
   si el 1 de junio aún no lo hay, empieza igual) y acaba cuando el Ayuntamiento la cierre (su ordenanza permite
   alargarla hasta el 15 de septiembre). Fuera de temporada, un fin de semana o festivo con 25 °C o más de máxima en
   Algeciras también lleva story de playa. Contenido: estado del mar, viento y temperatura del agua de las playas
   del Campo, primero las de Algeciras (Getares, El Rinconcillo...), con la predicción de playas de AEMET. Antes del
   1 de mayo de 2027 amplía `radar_tiempo.py` con esa predicción y crea el tipo `playa` en `historias.py`.
8. **`cta`** — «¿Todavía no nos sigues?», siempre la última.

**Fotos de las stories:** cada story lleva su propia foto, relacionada con lo que cuenta (la del tiempo, del
paisaje del día o del mar si hay levante; la agenda, del sitio o la fiesta; la efeméride, del lugar). Nunca la
misma foto en dos stories del mismo día ni la misma del día anterior.

Las encuestas, preguntas y stickers de enlace no se pueden poner por API: no los simules. Cierra con preguntas en
texto («¿La usas? Respóndenos») que invitan a contestar por privado.
`python3 sistema/historias.py piezas/<fecha>/historias.json` y revisa `revision_stories.jpg` y cada story con Read.

## 5. Textos

Estilo (heredado de la guía de copies): gancho propio en la primera línea, lo importante antes del «ver más»,
frases directas, cero exageración, 1–2 emojis como mucho y nunca detrás de un punto. Sin hashtags, sin URL,
sin @. Cierre que invite a algo: guardar, comentar, compartir con quien corresponda o seguir
(«Síguenos para más del Campo»). Varía arranques y cierres de un día a otro.

- Copy de Instagram/Facebook: 2–4 líneas.
- TikTok: la misma idea, más corta.
- YouTube Shorts: título de hasta 60 caracteres, descripción de 1–2 líneas.
- **Créditos**: solo en el primer comentario y muy breves, con este formato:
  `📷 Wikimedia Commons: Autor1, Autor2 (CC BY-SA) · 🎵 «Tema», Kevin MacLeod (CC BY 4.0)`.
  Los autores salen de `medios/<pedido>/creditos.json`. En TikTok no hay primer comentario: añade esa línea al
  final de la descripción. Si una pieza no usa material ajeno (post tipográfico), no lleva créditos.

## 6. Publicar (Metricool)

1. Copia los finales a `publicar/<fecha>/` (`reel.mp4`, `portada.jpg`, las láminas `lamina_NN_3x4.jpg` y `_4x5.jpg`,
   y `story_*.jpg`) con `git add -f`,
   commit y push. URL pública: `https://raw.githubusercontent.com/fj-media/campogibraltareno/main/publicar/<fecha>/<archivo>`.
   Comprueba con `curl -sI` que responde 200 antes de seguir.
2. `getBrandSettings`: la marca tiene que ser **El Campogibraltareño, blogId 8603470**, timezone Europe/Madrid.
   Si no coincide, no publiques nada.
3. `createScheduledPost` (autoPublish true, draft false):
   - **Horas** (buscando el máximo alcance):
     a) Llama a `getBestTimeToPostByNetwork` (instagram y tiktok) para hoy. Si devuelve valores mayores que 0,
        pon el **reel en la mejor hora del día** (la de más valor, entre las 9:00 y las 22:00) y el **carrusel
        siempre después del reel**, en la mejor hora que quede al menos 2 horas más tarde (orden de Javi: primero
        reel y luego post, para que la cuadrícula quede bien).
     b) Si todo sale a 0 (cuenta nueva, Metricool tarda unos 7 días en tener datos), usa estas horas por defecto,
        basadas en los estudios de 2026 (Metricool: pico de Instagram de 19 a 21 h y de TikTok a las 18 h;
        Iconosquare: tarde-noche y noches de fin de semana):
        lunes a viernes, reel 19:00 y carrusel 21:30; sábado y domingo, reel 20:00 y carrusel 22:00.
     c) **Stories: todos los días a las 09:00**, seguidas, una por minuto (09:00, 09:01, 09:02...) en el orden de arriba. Así las del día anterior
        acaban de caducar y la cuenta vuelve a aparecer «nueva» en la bandeja cada mañana, sin huecos.
     Apunta en el registro las horas usadas y de dónde salieron.
   - Carrusel: Instagram POST con todas las láminas `_3x4` en `media` (en orden); Facebook POST con las `_4x5`
     (publicación aparte); TikTok con las `_3x4` como carrusel de fotos (publicación aparte, `tiktokData.title`
     obligatorio = gancho corto). Créditos de fotos en el primer comentario.
   - Stories: Instagram STORY + Facebook STORY en la misma publicación, sin texto, una publicación por story.
   - Reel: Instagram REEL + Facebook REEL con `videoThumbnailUrl` = `portada.jpg`, `firstCommentText` = créditos;
     TikTok (descripción + créditos al final; `tiktokData.title` es obligatorio); YouTube `short`, `madeForKids` false, título y descripción.
   - Si alguna hora ya ha pasado, programa 15 minutos después de ahora.
   - Marca IA (`isAiGenerated`, `isAigc`, `isAiGeneratedContent`) en false: las imágenes son reales y la locución
     sintética es solo narración. Si algún día se usa imagen generada por IA, en true.

## 7. Frenos

**Día de luto o catástrofe.** Antes de elegir temas, busca en la web noticias de las últimas 24 horas: si ha
pasado una tragedia de primer orden que tenga al país o a la comarca en shock (tipo accidente de Adamuz, catástrofe
natural con víctimas, atentado, tragedia con muchas víctimas en el Campo o en la provincia de Cádiz), **no se
programa nada alegre ese día**. Un suceso corriente, aunque haya un fallecido, no frena nada; ante la duda, no se
frena (ni reel, ni carrusel, ni
juego, ni agenda). Si afecta al Campo, como mucho una story sobria de condolencia con la marca, sin fotos del
suceso y sin datos que no sean oficiales; nunca contamos el suceso (no somos un medio de noticias). Si hay avisos
oficiales útiles (cortes, teléfonos de emergencia), solo los copiados de la fuente oficial.
La tarea «Freno El Campogibraltareño» revisa lo mismo dos veces al día y pasa a borrador lo que esté programado.
Si al empezar el día hay en Metricool borradores de un freno anterior y ya no hay motivo de luto, reprograma esos
borradores en lugar de crear piezas nuevas para ese hueco (sin repetir tema con lo ya publicado).

No programes nada (y deja el día sin publicar) si: algún dato no se ha podido verificar, la revisión visual
muestra fallos que no sabes arreglar, falla la voz, la mezcla o el render, la URL no responde o la marca de
Metricool no coincide. Puede salir solo una de las dos piezas si la otra falla.
Apunta siempre el resultado en `registro/publicados.json`:
```json
{"fecha":"2026-12-06","reel":{"tema":"...","lugares":["..."],"musica":"...","estado":"programado 20:30"},
 "post":{"tema":"...","tipo":"ficha","fondo":"arena","estado":"programado 13:30"},"incidencias":""}
```
Commit y push del registro al final.
