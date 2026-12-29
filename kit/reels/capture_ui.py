"""Captura las pantallas reales del test de perfil (celular 390x720, x3) para el reel de demostración."""
import sys, asyncio, http.server, threading, functools, json
ROOT = sys.argv[1]; OUT = sys.argv[2]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
PICK = [0, 1, 0, 2, 1]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 720}, device_scale_factor=3)
        pg = await ctx.new_page()
        await pg.goto(f"http://127.0.0.1:{port}/index.html#club"); await pg.wait_for_timeout(6500)
        await pg.screenshot(path=f"{OUT}/club.jpg", type="jpeg", quality=92)
        r = await pg.evaluate("(()=>{const r=document.getElementById('perfil-open').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        meta = {"club_btn": r, "steps": []}
        await pg.click("#perfil-open"); await pg.wait_for_timeout(700)
        for k in range(5):
            await pg.mouse.move(2, 2); await pg.evaluate("document.activeElement && document.activeElement.blur()"); await pg.wait_for_timeout(450)
            await pg.screenshot(path=f"{OUT}/q{k+1}.jpg", type="jpeg", quality=92)
            rects = await pg.evaluate("[...document.querySelectorAll('.qopts button')].map(b=>{const r=b.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})")
            meta["steps"].append({"q": await pg.inner_text("#qz-t"), "rect": rects[PICK[k]]})
            btns = await pg.query_selector_all(".qopts button"); await btns[PICK[k]].click(); await pg.wait_for_timeout(500)
        await pg.mouse.move(2, 2); await pg.evaluate("document.activeElement && document.activeElement.blur()"); await pg.wait_for_timeout(900)
        await pg.screenshot(path=f"{OUT}/res.jpg", type="jpeg", quality=92)
        meta["perfil"] = await pg.inner_text("#qz-t")
        meta["res"] = await pg.evaluate("[...document.querySelectorAll('.qres a b')].map(b=>b.textContent)")
        json.dump(meta, open(f"{OUT}/ui.json", "w"), ensure_ascii=False, indent=1)
        print(json.dumps(meta, ensure_ascii=False))
        await b.close()
asyncio.run(main())
