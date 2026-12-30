import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "tools" / "shots"
OUT.mkdir(parents=True, exist_ok=True)


def cs_js(selector):
    return f"""() => {{
        const el = document.querySelector({json.dumps(selector)});
        if (!el) return null;
        const s = getComputedStyle(el);
        return {{
            cls: el.className,
            animationName: s.animationName,
            animationDuration: s.animationDuration,
            animationDirection: s.animationDirection,
            animationIterationCount: s.animationIterationCount,
            animationTimingFunction: s.animationTimingFunction,
            animationPlayState: s.animationPlayState,
            transformOrigin: s.transformOrigin,
            transform: s.transform,
            transitionDuration: s.transitionDuration,
            transitionTimingFunction: s.transitionTimingFunction,
            visibility: s.visibility,
        }};
    }}"""


async def main():
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # ---------- MOBILE ----------
        pg = await b.new_page(viewport={"width": 414, "height": 896}, device_scale_factor=1)
        pg.on("pageerror", lambda e: errors.append(f"mobile: {e}"))
        await pg.goto(URL)
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=OUT / "m_cover.png")
        await pg.wait_for_timeout(2200)
        await pg.screenshot(path=OUT / "m_cover_settled.png")

        print("=== MOBILE COVER CHECKS ===")
        for label, sel in [
            ("cover.arch", "#cover .cover-arch-bg .orn-el"),
            ("cover.sakura-tl.slide", "#cover .corner-tl .orn-el"),
            ("cover.sakura-tl.sway", "#cover .corner-tl img"),
            ("cover.sakura-tr.sway", "#cover .corner-tr img"),
            ("cover.side-l(tree)", "#cover .side-l img"),
            ("cover.f-bush-l(flower-1)", "#cover .f-bush-l"),
            ("cover.f-bouquet-r(flower-2)", "#cover .f-bouquet-r"),
            ("cover.f-peony-l(flower-3)", "#cover .f-peony-l"),
            ("cover.f-pampas-l(flower-4)", "#cover .f-pampas-l"),
            ("cover.f-lily-r(flower-5)", "#cover .f-lily-r"),
            ("cover.portrait", "#cover .portrait-wrap"),
            ("cover.title", "#cover .cover-title"),
            ("cover.cta", "#cover .cover-cta"),
        ]:
            info = await pg.evaluate(cs_js(sel))
            print(f"  {label}: {info}")

        # Open invitation
        await pg.click("#btnOpen")
        await pg.wait_for_timeout(1900)
        print("\n=== MOBILE HEADER CHECKS (after open + 1.9s) ===")
        for label, sel in [
            ("header.arch-bg", "#home .arch-bg"),
            ("header.gunungan", "#home .gunungan"),
            ("header.logo-wrap", "#home .logo-wrap"),
            ("header.hero-names", "#home .hero-names"),
            ("header.hero-sub", "#home .hero-sub"),
            ("header.mouse_scroll", "#home .mouse_scroll"),
            ("header.arrow1", "#home .m_scroll_arrows.unu"),
            ("header.arrow2", "#home .m_scroll_arrows.doi"),
            ("header.arrow3", "#home .m_scroll_arrows.trei"),
            ("music.fab", "#musicBtn"),
        ]:
            info = await pg.evaluate(cs_js(sel))
            print(f"  {label}: {info}")
        # Check musicPulse when playing (without .paused)
        mp = await pg.evaluate("""() => {
            const b = document.getElementById('musicBtn');
            const had = b.classList.contains('paused');
            b.classList.remove('paused');
            const s = getComputedStyle(b);
            const res = { animationName: s.animationName, animationDuration: s.animationDuration, animationIterationCount: s.animationIterationCount };
            if (had) b.classList.add('paused');
            return res;
        }""")
        print(f"  music.fab (playing): {mp}")

        await pg.wait_for_timeout(2000)
        await pg.screenshot(path=OUT / "v_home.png")

        # Scroll to Venue
        await pg.evaluate("document.getElementById('venue').scrollIntoView()")
        await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelector('#venue .ribbon-venue').scrollIntoView({block:'center'})")
        await pg.wait_for_timeout(1000)
        print("\n=== MOBILE VENUE CHECKS ===")
        for label, sel in [
            ("venue.ribbon1", "#venue .event .ribbon-venue"),
            ("venue.pin-head", "#venue .event .pin-head"),
            ("venue.ring.st1", "#venue .event .st1"),
            ("venue.dot", "#venue .event .dot"),
            ("venue.event-card", "#venue .event .event-card"),
            ("home.f-bush-l(paused?)", "#home .f-bush-l"),
            ("home.gunungan(paused?)", "#home .gunungan"),
        ]:
            info = await pg.evaluate(cs_js(sel))
            print(f"  {label}: {info}")
        await pg.wait_for_timeout(2400)
        await pg.screenshot(path=OUT / "v_venue.png")

        # Scroll to RSVP
        await pg.evaluate("document.getElementById('rsvp').scrollIntoView()")
        await pg.wait_for_timeout(1600)
        print("\n=== MOBILE RSVP CHECKS ===")
        for label, sel in [
            ("rsvp.gunungan", "#rsvp .gunungan"),
            ("rsvp.input1", "#rsvpForm input[name=name]"),
            ("rsvp.button", "#rsvpForm button"),
        ]:
            info = await pg.evaluate(cs_js(sel))
            print(f"  {label}: {info}")
        await pg.screenshot(path=OUT / "v_rsvp.png")

        # Scroll to Thank You
        await pg.evaluate("document.getElementById('thanks').scrollIntoView()")
        await pg.wait_for_timeout(2600)
        print("\n=== MOBILE THANK YOU CHECKS ===")
        for label, sel in [
            ("thanks.gunungan", "#thanks .gunungan"),
            ("thanks.arch-bg", "#thanks .arch-bg"),
            ("thanks.photo", "#thanks .oval-photo.big"),
            ("thanks.title", "#thanks .title"),
        ]:
            info = await pg.evaluate(cs_js(sel))
            print(f"  {label}: {info}")
        await pg.wait_for_timeout(2300)
        await pg.screenshot(path=OUT / "v_thanks.png")

        # Test progress bar transform
        prog = await pg.evaluate("getComputedStyle(document.getElementById('progress')).transform")
        print(f"\n  progress transform at bottom: {prog}")

        # ---------- DESKTOP ----------
        d = await b.new_page(viewport={"width": 1366, "height": 768})
        d.on("pageerror", lambda e: errors.append(f"desktop: {e}"))
        await d.goto(URL)
        await d.wait_for_timeout(1000)
        t_before = await d.evaluate("getComputedStyle(document.querySelector('.side-photo')).transform")
        await d.click("#btnOpen")
        await d.wait_for_timeout(150)
        t_during = await d.evaluate(cs_js(".side-photo"))
        await d.wait_for_timeout(1600)
        await d.screenshot(path=OUT / "d_open.png")
        await d.wait_for_timeout(4200)
        t_after = await d.evaluate("getComputedStyle(document.querySelector('.side-photo')).transform")
        print("\n=== DESKTOP SIDE PANEL CHECKS ===")
        print(f"  side-photo before: {t_before}")
        print(f"  side-photo during: {t_during}")
        print(f"  side-photo after 5.8s: {t_after}")

        # Verify cover & side-panel flower animations on desktop
        print(f"  side-text h2: {await d.evaluate(cs_js('.side-text h2'))}")
        print(f"  side-fl-l: {await d.evaluate(cs_js('.side-fl-l'))}")

        await b.close()

    print("\n=== PAGE ERRORS ===")
    print(errors if errors else "NONE")


asyncio.run(main())
