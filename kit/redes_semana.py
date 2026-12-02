"""
Piezas de Instagram de la semana — ML Importaciones
====================================================
Uso (desde la raíz del repo):  python3 kit/redes_semana.py social/AAAA-MM-DD/piezas.json
Escribe cada imagen al lado del piezas.json. Ver social/ESTRATEGIA-DICIEMBRE.md.

Tipos de pieza (campo "tipo"):
  combo    -> feed 1080x1350. {"combo": "<n del combo en combos.json>", "titular": [l1, l2]}
  producto -> feed 1080x1350. {"items": [ids], "volanta", "titular": [l1, l2], "dato", "bajada", "bullets": [..]}
  vendedores -> feed 1080x1350. {"titular": [l1, l2], "bajada"}  (programa de vendedores asociados, ver COMISION)
  historia -> 1080x1920.      {"items": [ids], "volanta", "titular": [l1, l2, l3], "dato", "bajada", "bullets": [..], "cta"}
Todos llevan "archivo" (nombre de salida .jpg). Textos en HTML con entidades (&aacute; ...).
Reglas de voz y formato: skill ml-piezas (voseo, sin "OFERTA", máx. 3 emojis, firma fija).
"""

import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIOLETA, DORADO, TEXTO, APOYO, LINEA = "#2D1B4E", "#D4AF37", "#FBFAFC", "#D6CBE8", "#4A3670"
FIRMA = "&#128205; Esteban Echeverr&iacute;a &middot; Env&iacute;os a todo el pa&iacute;s<br>Escribime y te asesoro sin compromiso."
FUENTES = "file:///" + os.path.join(RAIZ, "kit", "fonts").replace("\\", "/")

SITE = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()
PRECIO = {m.group(1): int(m.group(2)) for m in re.finditer(r"\{id:'([\w-]+)',.*?price:(\d+)", SITE)}
NOMBRE = {m.group(1): m.group(2).replace("’", "&rsquo;") for m in re.finditer(r"\{id:'([\w-]+)',n:'([^']+)'", SITE)}

# Vendedores asociados (reemplaza a los packs de reventa desde el 2/12/2026): sin inversión ni stock,
# comisión sobre ventas pagadas y entregadas a clientes nuevos que llegan con el link personal (?o=ref-...).
# Ejemplo con el Khamrah porque es el precio mediano del catálogo.
COMISION, COMISION_ALTA, VENTAS_PARA_ALTA, EJEMPLO = 0.10, 0.15, 5, "khamrah"


def ars(n):
    return "ARS " + format(int(n), ",").replace(",", ".")


def frascos(ids, w, h, destino):
    lienzo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    n = len(ids)
    ims = []
    for i, pid in enumerate(ids):
        im = Image.open(os.path.join(RAIZ, "hd", pid + ".webp")).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        alto = int(h * 0.92 * (1.0 if n == 1 or (n == 3 and i == 1) else 0.78 if n == 3 else 0.85))
        ims.append(im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS))
    total = sum(i.width for i in ims)
    sep = max(10, (w - total) // (n + 1))
    if total + sep * (n + 1) > w:
        k = (w - 40 * (n + 1)) / total
        ims = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in ims]
        total, sep = sum(i.width for i in ims), 40
    x = (w - total - sep * (n - 1)) // 2
    for im in ims:
        sombra = Image.new("RGBA", (im.width, 40), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).ellipse((im.width * .1, 8, im.width * .9, 34), fill=(8, 4, 16, 150))
        lienzo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(9)), (x, h - 44))
        lienzo.alpha_composite(im, (x, h - im.height - 18))
        x += im.width + sep
    lienzo.save(destino)


def css(w, h):
    return f"""<meta charset='utf-8'><style>
@font-face{{font-family:InterK;src:url('{FUENTES}/inter-latin-400-normal.woff2')}}
@font-face{{font-family:InterK;font-weight:700;src:url('{FUENTES}/inter-latin-600-normal.woff2')}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{w}px;height:{h}px;background:{VIOLETA};color:{TEXTO};font-family:'Liberation Sans',InterK,Arial,sans-serif;overflow:hidden;
 background-image:radial-gradient(60% 40% at 50% 55%,rgba(212,175,55,.16),rgba(45,27,78,0) 70%)}}
.serif{{font-family:'Liberation Serif',Georgia,'DejaVu Serif',serif;font-weight:400}}
.gold{{color:{DORADO}}}
.vol{{color:{DORADO};font-size:28px;letter-spacing:.14em;text-transform:uppercase}}
.dato{{border-left:6px solid {DORADO};padding:4px 0 4px 26px}}
li{{list-style:none;margin-top:10px}}
.btn{{display:inline-block;border:3px solid {DORADO};border-radius:999px;padding:14px 36px}}
.firma{{color:{APOYO};line-height:1.45}}
.feed{{padding:0 70px;height:100%;display:flex;flex-direction:column;justify-content:center}}
</style>"""


def lista(bullets, tam=28, color=TEXTO):
    return f'<ul style="font-size:{tam}px;color:{color};margin-top:18px">' + "".join(
        f'<li><span class="gold">&rarr;</span> {b}</li>' for b in bullets) + "</ul>"


def pie():
    return f"""<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:30px">
    <p class="firma" style="font-size:24px">{FIRMA}</p><p class="btn" style="font-size:26px">Escribime</p></div>"""


def pieza(p, carpeta, combos):
    t = p.get("titular", ["", ""])
    if p["tipo"] == "combo":
        c = combos[p["combo"]]
        suelto = sum(PRECIO[i] for i in c["items"])
        frascos(c["items"], 940, 520, os.path.join(carpeta, "_f.png"))
        return (1080, 1350), css(1080, 1350) + f"""<div class="feed">
  <p class="vol">Combo de la semana &middot; {c['tag']}</p>
  <h1 class="serif" style="font-size:66px;line-height:1.06;margin-top:16px">{t[0]}<br><span class="gold">{t[1]}</span></h1>
  <img src="_f.png" style="display:block;width:940px;height:520px;margin-top:18px">
  <div class="dato" style="margin-top:18px">
    <p style="font-size:30px;color:{APOYO}">{' + '.join(NOMBRE[i] for i in c['items'])}</p>
    <p style="font-size:60px;font-weight:700;margin-top:6px">Te ahorr&aacute;s {ars(suelto - c['price'])}</p>
    <p style="font-size:28px;color:{APOYO};margin-top:4px">Por separado {ars(suelto)} &middot; el combo, {ars(c['price'])}</p>
  </div>{pie()}</div>"""
    if p["tipo"] == "producto":
        frascos(p["items"], 940, 560, os.path.join(carpeta, "_f.png"))
        return (1080, 1350), css(1080, 1350) + f"""<div class="feed">
  <p class="vol">{p['volanta']}</p>
  <h1 class="serif" style="font-size:66px;line-height:1.06;margin-top:16px">{t[0]}<br><span class="gold">{t[1]}</span></h1>
  <img src="_f.png" style="display:block;width:940px;height:560px;margin-top:18px">
  <div class="dato" style="margin-top:18px"><p style="font-size:56px;font-weight:700">{p['dato']}</p>
    <p style="font-size:28px;color:{APOYO}">{p.get('bajada', '')}</p></div>
  {lista(p.get('bullets', []))}{pie()}</div>"""
    if p["tipo"] == "vendedores":
        k = PRECIO[EJEMPLO]
        filas = "".join(f"""<div style="display:flex;justify-content:space-between;align-items:baseline;padding:22px 0;border-top:2px solid {LINEA}">
      <span><b style="font-size:40px">{a}</b><br><span style="font-size:26px;color:{APOYO}">{b}</span></span>
      <b class="gold" style="font-size:40px;text-align:right">{c}</b></div>""" for a, b, c in [
            ("Invert&iacute;s", "sin stock y sin cobrarle a nadie", "ARS 0"),
            (f"{COMISION:.0%} de cada venta", f"un {NOMBRE[EJEMPLO]} de {ars(k)}", ars(round(k * COMISION))),
            (f"{COMISION_ALTA:.0%} desde la {VENTAS_PARA_ALTA}.&ordf; venta", f"en todas las del mes: {VENTAS_PARA_ALTA} {NOMBRE[EJEMPLO]}", ars(round(k * VENTAS_PARA_ALTA * COMISION_ALTA)))])
        return (1080, 1350), css(1080, 1350) + f"""<div class="feed">
  <p class="vol">Vend&eacute; conmigo</p>
  <h1 class="serif" style="font-size:66px;line-height:1.06;margin-top:16px">{t[0]}<br><span class="gold">{t[1]}</span></h1>
  <p style="font-size:30px;color:{APOYO};margin-top:22px;line-height:1.35">{p.get('bajada', '')}</p>
  <div style="margin-top:30px">{filas}</div>
  {lista(['Yo traigo, entrego y cobro', 'Cobr&aacute;s los viernes por transferencia'])}
  {pie()}</div>"""
    if p["tipo"] == "historia":
        frascos(p["items"], 940, 560, os.path.join(carpeta, "_f.png"))
        return (1080, 1920), css(1080, 1920) + f"""<div style="position:absolute;inset:0;padding:270px 70px 0">
  <p class="vol" style="font-size:30px">{p['volanta']}</p>
  <h1 class="serif" style="font-size:72px;line-height:1.06;margin-top:18px">{t[0]}<br><span class="gold">{t[1]}</span><br>{t[2]}</h1>
  <img src="_f.png" style="display:block;width:940px;height:560px;margin-top:30px">
  <div class="dato" style="margin-top:30px"><p style="font-size:56px;font-weight:700">{p['dato']}</p>
    <p style="font-size:28px;color:{APOYO}">{p.get('bajada', '')}</p></div>
  {lista(p.get('bullets', []), 32, APOYO)}
  <p class="btn" style="font-size:32px;margin-top:30px">{p['cta']}</p>
  <p id="firma" class="firma" style="font-size:26px;margin-top:26px">{FIRMA}</p></div>"""
    raise ValueError("tipo desconocido: " + p["tipo"])


def main():
    ruta = sys.argv[1]
    carpeta = os.path.dirname(os.path.abspath(ruta))
    piezas = json.load(open(ruta, encoding="utf-8"))["piezas"]
    combos = {c["n"]: c for c in json.load(open(os.path.join(RAIZ, "combos.json"), encoding="utf-8"))["combos"]}
    errores = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for p in piezas:
            (w, h), doc = pieza(p, carpeta, combos)
            tmp = os.path.join(carpeta, "_p.html")
            open(tmp, "w", encoding="utf-8").write(doc)
            pg = br.new_page(viewport={"width": w, "height": h})
            pg.goto("file:///" + tmp.replace("\\", "/"))
            pg.wait_for_timeout(300)
            if pg.evaluate("document.body.scrollHeight") > h:
                print(f"ERROR {p['archivo']}: el contenido no entra, acortá textos"); errores += 1
            if p["tipo"] == "historia" and pg.evaluate("document.getElementById('firma').getBoundingClientRect().bottom") > h - 250:
                print(f"ERROR {p['archivo']}: la firma queda bajo la caja de respuesta"); errores += 1
            pg.screenshot(path=os.path.join(carpeta, p["archivo"]), type="jpeg", quality=90)
            pg.close()
            print("listo:", p["archivo"])
        br.close()
    for f in ("_p.html", "_f.png"):
        if os.path.exists(os.path.join(carpeta, f)):
            os.remove(os.path.join(carpeta, f))
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
