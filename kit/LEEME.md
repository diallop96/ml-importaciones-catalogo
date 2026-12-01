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
- Precio del combo: terminado en .900, con un descuento de entre 15 y 20 % sobre "por separado",
  por debajo de la suma de los PISO y con una ganancia (precio − suma de COSTO TOTAL) de al menos 25 % del precio.
  Si no se cumplen las tres condiciones a la vez, cambiar el combo.

## Reglas de marca (no negociables)
- Español rioplatense con voseo. Sin "che", "dale", "mirá". Sin mayúsculas para enfatizar, sin "OFERTA", "IMPERDIBLE" ni escasez inventada.
- Emojis solo de este grupo: 📍 ✅ 🤝 ⏳ 🇦🇪. Como máximo 3, nunca dos seguidos ni a mitad de frase. El 📍 va solo en la firma.
- El precio nunca aparece antes de un beneficio. En los textos de combos para Instagram va el ahorro o "desde ARS …", no el precio exacto.
- Firma fija: "📍 Esteban Echeverría · Envíos a todo el país / Escribime y te asesoro sin compromiso."
- Fórmula de descripción: dato que no sabían → por qué importa → hasta 4 viñetas con → → oferta como consecuencia → pregunta suave → firma.
- Cada pieza enseña algo y vende. Las noticias se usan solo como contexto positivo (clima, fechas, eventos, tendencias); nunca tragedias, política ni temas sensibles.
- Todo dato de noticias o tendencias tiene que estar verificado con búsqueda web, con la fuente.
