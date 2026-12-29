# Reels del test de perfil (Club ML)

Dos reels verticales (1080×1920, 30 fps) que llevan al test de perfil de la pantalla Club del catálogo.

- `reel.html?r=a`: "De 113 a tu perfil", 18 s. `reel.html?r=b`: demostración con la pantalla real del test, 20 s.
- `render_reel.py a|b SALIDA`: filma el reel y le suma la música. Con `--cuadros 2.9,8.9` saca cuadros sueltos para revisar antes de filmar.
- `music_reel.py`: música original, con golpe y campana en cada corte.
- `capture_ui.py RAIZ_DEL_REPO kit/reels/ui`: vuelve a capturar las pantallas reales del test (hay que correrlo si cambia el test en `index.html`).
- Los videos publicados quedan en `/reels/` en la raíz del repo, con dirección pública en el catálogo.

Reglas: sin precios del Club ni fechas hasta que estén confirmados; mismas reglas de marca que `kit/LEEME.md`.
