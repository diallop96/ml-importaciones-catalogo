"""Filma un reel del test de perfil. Uso (desde la raíz del repo):
  python3 kit/reels/render_reel.py a|b SALIDA_SIN_EXTENSION          -> SALIDA.mp4 (con música)
  python3 kit/reels/render_reel.py a|b CARPETA --cuadros 1.5,6,12    -> cuadros sueltos para revisar antes de filmar
Necesita: playwright con chromium, ffmpeg, numpy y scipy."""
import sys, os, asyncio, subprocess, time, http.server, threading, functools
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__)); R = sys.argv[1]; OUT = sys.argv[2]; FPS = 30
STILLS = [float(x) for x in sys.argv[sys.argv.index("--cuadros") + 1].split(",")] if "--cuadros" in sys.argv else None
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Hd, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmpdir = OUT + "_tramos"; info = {}

async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/kit/reels/reel.html?r={R}"); await pg.evaluate("window.ready")
        info["D"] = await pg.evaluate("window.D"); cuts = await pg.evaluate("window.CUTS"); info["cuts"] = cuts
        if STILLS:
            os.makedirs(OUT, exist_ok=True)
            for t in STILLS:
                await pg.evaluate(f"window.frame({t})"); await pg.screenshot(path=f"{OUT}/{R}_{t:05.2f}.jpg", type="jpeg", quality=88)
        else:
            os.makedirs(tmpdir, exist_ok=True)
            for k in range(len(cuts) - 1):
                tmp = f"{tmpdir}/p{k}.tmp.mp4"; t0 = time.time(); n = round((cuts[k + 1] - cuts[k]) * FPS)
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                       "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
                for i in range(n):
                    await pg.evaluate(f"window.frame({cuts[k] + i / FPS})")
                    ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
                ff.stdin.close()
                if ff.wait() != 0: raise SystemExit("ffmpeg falló")
                os.replace(tmp, f"{tmpdir}/p{k}.mp4"); print("tramo", k, n, "cuadros", round(time.time() - t0), "s", flush=True)
        if errs: raise SystemExit("errores en la página: " + "; ".join(errs))
        await b.close()
asyncio.run(render())
if STILLS: print("cuadros en", OUT); sys.exit(0)
wav = f"{tmpdir}/musica.wav"; cuts = info["cuts"]
subprocess.run([sys.executable, os.path.join(HERE, "music_reel.py"), wav, str(info["D"]), ",".join(str(c) for c in cuts[1:-1])], check=True)
with open(f"{tmpdir}/list.txt", "w") as f:
    for k in range(len(cuts) - 1): f.write(f"file '{os.path.abspath(tmpdir)}/p{k}.mp4'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmpdir}/list.txt", "-i", wav, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{tmpdir}/final.tmp.mp4"], check=True)
os.replace(f"{tmpdir}/final.tmp.mp4", OUT + ".mp4")
print("listo", OUT + ".mp4", os.path.getsize(OUT + ".mp4") // 1024, "KB")
