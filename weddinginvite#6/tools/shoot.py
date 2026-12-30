import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "tools" / "shots"
OUT.mkdir(exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # mobile cover
        pg = await b.new_page(viewport={"width": 414, "height": 896}, device_scale_factor=1)
        pg.on("console", lambda m: print("console:", m.text))
        pg.on("pageerror", lambda e: print("PAGEERROR:", e))
        await pg.goto(URL)
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=OUT / "m_cover.png")
        await pg.click("#btnOpen")
        await pg.wait_for_timeout(1800)
        h = await pg.evaluate("document.documentElement.scrollHeight")
        y = 0
        while y < h:
            await pg.evaluate(f"window.scrollTo(0,{y})")
            await pg.wait_for_timeout(120)
            y += 400
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.screenshot(path=OUT / "m_full.png", full_page=True)
        for sid in ["home", "rsvp", "thanks"]:
            await pg.evaluate(f"document.getElementById('{sid}').scrollIntoView()")
            await pg.wait_for_timeout(1600)
            await pg.screenshot(path=OUT / f"v_{sid}.png")
        print("height", h)
        # desktop
        d = await b.new_page(viewport={"width": 1366, "height": 768})
        await d.goto(URL)
        await d.wait_for_timeout(2500)
        await d.screenshot(path=OUT / "d_cover.png")
        await d.click("#btnOpen")
        await d.wait_for_timeout(2500)
        await d.screenshot(path=OUT / "d_open.png")
        await b.close()

asyncio.run(main())
