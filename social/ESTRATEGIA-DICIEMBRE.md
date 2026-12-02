# Estrategia de Instagram — diciembre 2026 (@m.l.importaciones)

## Objetivo del mes
Las ventas cayeron de 12 en agosto a 1 en noviembre y no entró ningún cliente nuevo en octubre ni en noviembre.
Diciembre es el mes con más regalos y con aguinaldo (se paga el 18/12), así que el contenido apunta a:
1. **Ticket más alto**: combos de regalo (2 o 3 perfumes en una compra).
2. **Clientes nuevos sin venta en persona**: todo lleva al catálogo y a WhatsApp.
3. **Vendedores asociados** (desde el 2/12 reemplazan a los packs de reventa): sin inversión ni stock, 10% de cada venta a clientes nuevos que llegan con su link personal, 15% en todas las del mes desde la 5.ª. Diego trae, entrega y cobra; paga comisiones los viernes. Los packs ya no se ofrecen.

Métrica de la semana (planilla "Consultas ML Importaciones"): consultas nuevas por origen, ventas cerradas, vendedores asociados activos.

## Reglas fijas
- Voz y formato: skill `ml-piezas` (voseo, sin "OFERTA" ni escasez inventada, máx. 3 emojis del set 📍 ✅ 🤝 ⏳ 🇦🇪, firma fija).
- Precios: perfumes = `index.html` (coinciden con COSTOS_PERFUMES); combos = `combos.json`; comisiones = `COMISION*` en `kit/redes_semana.py` (pieza tipo `vendedores`). No publicar packs de reventa.
- Combos: ganancia de al menos 35% del precio (regla en `kit/LEEME.md`).
- Plazo: se trabaja por encargo, la mayoría llega en 1 a 3 semanas. **Nunca prometer que llega para Navidad** después del 9/12.
- Muestra: 5 ml al 10% del precio del frasco, se descuenta si después lo lleva (lo dice la web).
- Marcas ajenas: "lo comparan con", nunca "es igual a". Comparaciones verificadas en `kit/LEEME.md`.
- Fotos genéricas: si una foto no es del frasco propio, no afirmar nada que solo muestre la foto.

## Ritmo semanal (5 publicaciones por semana, 5 de los 10 cupos de Buffer)
- 3 posts de feed: lun a vie a las 20:30, sábado a las 11:00.
- 2 historias: a las 10:00.
- Los otros 5 cupos de Buffer son de otra cuenta (diegui_96): **no tocarlos nunca**.

## Plan por semana
| Semana | Foco | Piezas |
|---|---|---|
| 3–7/12 (programada) | Combos de regalo + plazo para Navidad + vendedores | 3 combos, historia "pedilo esta semana", post vendedores (`social/2026-12/vendedores.jpg`) |
| 9–15/12 | Combos nuevos del lunes 7/12 + "si no llega al 24, regalá la muestra" | 3 posts de los combos de `combos.json`; historia muestra-regalo (5 ml al 10%, se descuenta del frasco); historia "¿te preguntan qué perfume regalar? Vendé conmigo" |
| 16–22/12 | Aguinaldo (18/12) + regalos de fin de año | post vendedores el 18/12 ("en la semana que más se regala, cobrá por recomendar"); historia "mañana cobrás el aguinaldo: regalá perfume" el 17/12; 2 posts de combos de la semana como regalo de Año Nuevo; historia de un perfume fresco |
| 23–29/12 | "Regalate vos" con el aguinaldo + verano | 2 posts de producto frescos (Salvo, Mandarin Sky, Hawas Fire, Mayar); 1 post combo; historia "¿te regalaron plata?" el 26/12; historia vendedores ("empezá enero con un ingreso extra, sin invertir") |
| 30/12–5/1 | Verano y vendedores de enero | 2 posts de frescos; 1 post vendedores ("empezá el año vendiendo, sin invertir"); 2 historias (muestra, asesoría) |

## Procedimiento de cada martes (tarea programada)
1. Leer este archivo, `combos.json` (lo actualiza la tarea de los lunes) y `kit/LEEME.md`.
2. Escribir `social/AAAA-MM-DD/piezas.json` (fecha del martes) con las 5 piezas de la semana que empieza el miércoles.
3. `python3 kit/redes_semana.py social/AAAA-MM-DD/piezas.json` y revisar cada imagen (textos cortados, acentos).
4. Rama `social/AAAA-MM-DD`, commit, push y PR. No pushear a `main`.
5. Esperar el deploy de vista previa de Vercel de esa rama (estado READY) y comprobar que cada imagen responde 200 en
   `https://<url-del-deploy>/social/AAAA-MM-DD/<archivo>`.
6. En Buffer (canal m.l.importaciones `6ac55da76a5c39ccb63587c3`): contar los posts programados de toda la organización;
   programar como máximo `10 − programados` piezas (hasta 5), con `customScheduled`, texto con firma y alt text.
7. Agregar al PR un comentario con la lista de lo programado (fecha, tipo, texto corto) y lo que no entró.
