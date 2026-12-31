"""Exercise all product and private family links against the local DF pair."""

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        b = getattr(pw, engine).launch()
        for theme in ("light", "dark"):
            p = b.new_page(color_scheme=theme, reduced_motion="reduce")
            p.set_default_timeout(6000)
            for port, route, count in [
                (4386, "/", 5),
                (4386, "/type/", 4),
                (4387, "/system/", 4),
            ]:
                p.goto(f"http://127.0.0.1:{port}" + route)
                p.evaluate("document.fonts.ready")
                samples = p.locator("[data-ui=sample]")
                assert samples.count() == count
                for a in samples.all():
                    p.mouse.move(1, 1)
                    p.evaluate("document.activeElement.blur()")
                    color = 'e=>getComputedStyle(e.querySelector("span[data-family]")).color'
                    normal = a.evaluate(color)
                    for state in ["hover", "focus"]:
                        if state == "hover":
                            a.hover()
                        else:
                            p.mouse.move(1, 1)
                            p.keyboard.press("Tab")
                            a.focus()
                            assert a.evaluate(
                                "e=>e.matches(':focus-visible') && getComputedStyle(e).outlineStyle!=='none'"
                            )
                        assert a.evaluate(color) != normal, (
                            engine,
                            theme,
                            route,
                            state,
                            a.inner_text(),
                        )
                        assert a.evaluate(
                            """a=>[a,...a.querySelectorAll('span[data-family]')].every(e=>[null,'::before','::after'].every(k=>getComputedStyle(e,k).textDecorationLine==='none'))"""
                        )
                print(engine, theme, route, count, flush=True)
            p.close()
        b.close()
