# Kit del video semanal · "Los combos de la semana"

Video vertical de 35 s (1080×1920) con 3 combos de perfumes del catálogo, armados según las noticias y tendencias de la semana.
Lo corre una tarea programada cada lunes. Cada ejecución empieza de cero: todo lo que necesita está en esta carpeta y en `../hd/`.

## Archivos
- `semana.html`: la plantilla del video. Lee `semana.json`.
- `semana.json`: los datos de la semana (se reescribe cada vez). `semana.ejemplo.json` muestra el formato.
- `music_semana.py`: música original sincronizada con los cortes (4,5 · 13 · 21,5 · 30 s). `--navidad` suma cascabeles y celesta.
- `render_semana.py`: arma el video. Uso desde la raíz del repo: `python3 kit/render_semana.py /tmp/salida/Combos_Semana_AAAA-MM-DD`.
  Deja `…mp4` (calidad alta) y `…_liviano.mp4` (menos de 10 MB, para WhatsApp).
- `fonts/`: Inter y Cormorant Garamond (licencia OFL).
- Necesita Python con `playwright` (Chromium instalado), `numpy`, `scipy` y `ffmpeg`.

## Perfumes disponibles (tienen recorte HD en ../hd/)
| id | Nombre en pantalla | Fila en la planilla (hoja COSTOS_PERFUMES, columna Producto) | Para | Momento | Estilo |
|---|---|---|---|---|---|
| khamrah | Khamrah | Khamrah | Unisex | Noche | dulce, especiado |
| yara | Yara | Yara Pink | Mujer | Día | dulce |
| club-de-nuit-intense | Club de Nuit Intense | Club De Nuit Intense | Hombre | Noche | intenso, ahumado |
| asad | Asad | Asad | Hombre | Noche | intenso, especiado |
| hayaati-gold-elixir | Hayaati Gold Elixir | Hayati Gold Elixir | Unisex | Noche | dulce, frutal, cuero |
| hawas-fire | Hawas Fire | Hawas Fire | Hombre | Ocasión | fresco con ámbar |
| oud-for-glory | Oud for Glory | Badee Out For Glory | Unisex | Ocasión | intenso, oud |
| salvo | Salvo | Salvo | Hombre | Día | fresco, especiado |
| 9pm | 9pm | 9pm Black | Hombre | Noche | dulce |
| mandarin-sky | Mandarin Sky | Odyssey Mandarine Sky | Hombre | Día | fresco, cítrico |
| yara-candy | Yara Candy | Yara Candy | Mujer | Día | dulce, frutal |
| mayar | Mayar | Mayar Natural | Mujer | Día | fresco, floral frutal |
| noble-blush | Noble Blush | Badee Noble Blush | Mujer | Ocasión | dulce, cremoso |

Comparaciones ya verificadas (decir siempre "lo comparan con", nunca "es igual a"): Khamrah → Angels' Share de Kilian · Club de Nuit Intense → Aventus de Creed ·
Asad → Sauvage Elixir de Dior · Salvo → Sauvage de Dior · 9pm → Ultra Male de Jean Paul Gaultier · Mandarin Sky → Scandal Pour Homme · Oud for Glory → Oud for Greatness de Initio.

## Precios
Planilla "Cierres ML" (Google Sheets, id `1siQNeK-Xm4Lfmxq5WeyfrrWXwNLbyXqA5-7sIE22eCQ`), hoja `COSTOS_PERFUMES`:
columna B Producto, H COSTO TOTAL, J PRECIO DE CIERRE, L PISO negociable. Leer siempre los valores del día.
- Por separado = suma de los PRECIO DE CIERRE.
- Precio del combo: terminado en .900, el más bajo que deje una ganancia (precio − suma de COSTO TOTAL)
  de al menos 35 % del precio (regla del cierre semanal). Con los costos actuales eso da un ahorro de ~7 % sobre "por separado".
  Fórmula: redondear hacia arriba a .900 el valor suma(COSTO TOTAL) ÷ 0,65.
  Si no se cumplen las tres condiciones a la vez, cambiar el combo.

## Reglas de marca (no negociables)
- Español rioplatense con voseo. Sin "che", "dale", "mirá". Sin mayúsculas para enfatizar, sin "OFERTA", "IMPERDIBLE" ni escasez inventada.
- Emojis solo de este grupo: 📍 ✅ 🤝 ⏳ 🇦🇪. Como máximo 3, nunca dos seguidos ni a mitad de frase. El 📍 va solo en la firma.
- El precio nunca aparece antes de un beneficio. En los textos de combos para Instagram va el ahorro o "desde ARS …", no el precio exacto.
- Firma fija: "📍 Esteban Echeverría · Envíos a todo el país / Escribime y te asesoro sin compromiso."
- Fórmula de descripción: dato que no sabían → por qué importa → hasta 4 viñetas con → → oferta como consecuencia → pregunta suave → firma.
- Cada pieza enseña algo y vende. Las noticias se usan solo como contexto positivo (clima, fechas, eventos, tendencias); nunca tragedias, política ni temas sensibles.
- Todo dato de noticias o tendencias tiene que estar verificado con búsqueda web, con la fuente.

## Publicación automática (la hace la tarea de cada lunes)
Solo se publica si pasan TODOS los controles: tema con fuente verificada de esta semana, los 3 combos cumplen la regla de precios
(calculada con código), los cuadros revisados sin textos cortados ni faltas, y la descripción respeta las reglas de marca.
Si algo falla, no se publica nada: se manda el material a Diego para que lo revise.

1. Video con dirección pública: copiar `…_liviano.mp4` a `semana/AAAA-MM-DD.mp4` en la raíz del repo.
2. Combos en la página: escribir `combos.json` en la raíz del repo con este formato (items con los ids del catálogo; price = precio del combo):
   {"volanta": "Los combos de la semana", "titulo": "Texto con <span class=\"serif\">parte en dorado.</span>", "bajada": "…",
    "combos": [{"n": "Nombre", "tag": "Para él", "ln": "Ángulo en una línea", "items": ["id1", "id2", "id3"], "price": 209900}, …]}
   La página arma sola el ahorro, los frascos y el botón de WhatsApp.
3. Commit y push a `main` del repo diallop96/ml-importaciones-catalogo (pedir acceso de escritura con add_repo si hace falta).
4. Publicar en Vercel con la herramienta create_deployment: teamId `team_CGvtgO9RgxkzyTYedWdgFHxT`, project `prj_6a4s9UzlMcAFA1aSDY1uTlO2AfRY`,
   target `production`, gitSource {type: github, org: diallop96, repo: ml-importaciones-catalogo, ref: main, sha: el commit nuevo}.
   Esperar a que get_deployment diga READY. El video queda en https://ml-importaciones-catalogo.vercel.app/semana/AAAA-MM-DD.mp4
5. Instagram con Windsor.ai (connector `instagram`, cuenta `17841480522544665`, @m.l.importaciones):
   - Reel: execute_action `create_video_post` con video_url (la del paso 4), caption (la descripción, máximo 2200 caracteres), share_to_feed true, thumb_offset 9000.
   - Historia: execute_action `create_story` con el mismo video_url.
6. Los estados de WhatsApp no se pueden publicar por API: se le mandan a Diego listos para copiar.
