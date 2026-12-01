"""Renderiza el video semanal de 3 combos.
Uso (desde la raíz del repo):  python3 kit/render_semana.py SALIDA_SIN_EXTENSION
Lee kit/semana.json. Genera SALIDA.mp4 (calidad alta) y SALIDA_liviano.mp4 (< 10 MB, para WhatsApp).
Necesita: playwright con chromium, ffmpeg, numpy y scipy."""
import sys, os, json, asyncio, subprocess, time, http.server, threading, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "kit"); OUT = sys.argv[1]; FPS = 30; D = 35
os.makedirs(os.path.dirname(os.path.abspath(OUT)) or ".", exist_ok=True)
CF = json.load(open(os.path.join(KIT, "semana.json")))
for c in CF["combos"]:
    for i in c["ids"]:
        assert os.path.exists(os.path.join(ROOT, "hd", i + ".webp")), "falta el recorte HD de " + i
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmpdir = OUT + "_tramos"; os.makedirs(tmpdir, exist_ok=True)

async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("pageerror", lambda e: print("error en la página:", e))
        await pg.goto(f"http://127.0.0.1:{port}/kit/semana.html"); await pg.evaluate("window.ready")
        for k in range(5):
            tmp = f"{tmpdir}/p{k}.tmp.mp4"; t0 = time.time()
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for i in range(7 * FPS):
                await pg.evaluate(f"window.frame('all', {k * 7 + i / FPS})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() != 0: raise SystemExit("ffmpeg falló")
            os.replace(tmp, f"{tmpdir}/p{k}.mp4"); print("tramo", k, round(time.time() - t0), "s", flush=True)
        await b.close()
asyncio.run(render())
wav = f"{tmpdir}/musica.wav"
subprocess.run([sys.executable, os.path.join(KIT, "music_semana.py"), wav] + (["--navidad"] if CF.get("navidad") else []), check=True)
with open(f"{tmpdir}/list.txt", "w") as f:
    for k in range(5): f.write(f"file '{tmpdir}/p{k}.mp4'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmpdir}/list.txt", "-i", wav, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{tmpdir}/final.tmp.mp4"], check=True)
os.replace(f"{tmpdir}/final.tmp.mp4", OUT + ".mp4")
pl = f"{tmpdir}/pass"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT + ".mp4", "-c:v", "libx264", "-preset", "medium", "-b:v", "1950k", "-pass", "1", "-passlogfile", pl, "-an", "-f", "mp4", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT + ".mp4", "-c:v", "libx264", "-preset", "medium", "-b:v", "1950k", "-maxrate", "3000k", "-bufsize", "4000k",
                "-pass", "2", "-passlogfile", pl, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", f"{tmpdir}/liv.tmp.mp4"], check=True)
os.replace(f"{tmpdir}/liv.tmp.mp4", OUT + "_liviano.mp4")
print("listo", OUT + ".mp4", os.path.getsize(OUT + ".mp4") // 1024, "KB ·", OUT + "_liviano.mp4", os.path.getsize(OUT + "_liviano.mp4") // 1024, "KB")
