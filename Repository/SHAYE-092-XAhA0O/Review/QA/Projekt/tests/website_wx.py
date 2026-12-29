"""WX01–05 · rendered private portfolio, no Studio writes."""
from playwright.sync_api import sync_playwright
from browser import run_axe


def check(value, context):
    if not value:
        raise RuntimeError(context)


def visit(page, slug):
    response = page.goto("http://127.0.0.1:4328/" + slug)
    check(response and response.ok, slug)
    page.evaluate("document.fonts.ready")
    check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url)
    issues = run_axe(page)
    check(not issues, (page.url, issues))


def link(page, target):
    return page.locator(f'main a[href="{target}"]:visible').first


def exercise(page, width):
    page.set_default_timeout(5000)
    visit(page, "")
    check(page.locator("main h1:visible").first.inner_text().strip(), "name")
    if width == 390:
        page.locator("#menu").press("Enter")
    for href, label in [("/work/", "Arbeiten"), ("/projects/", "Software")]:
        item = page.locator(f'#primary a[href="{href}"]')
        check(item.is_visible() and item.text_content().strip() == label, label)
    page.locator('#primary a[href="/work/"]').press("Enter")
    page.wait_for_url("**/work/")
    visit(page, "work/")
    cards = page.locator("#archiv .grid > *")
    check(cards.count() and cards.evaluate_all(
        "els => els.every(e => e.getBoundingClientRect().width > 100)"
    ), "compressed archive")
    for slug in ("oase/", "shaye-design/"):
        visit(page, slug)
        for anchor in ("#kontext", "#strecke"):
            link(page, anchor).press("Enter")
            page.wait_for_url("**/" + slug + anchor)
            check(page.locator(anchor).is_visible(), anchor)
        check(link(page, "/kontakt/").is_visible(), slug)
        link(page, "/about/").press("Enter")
        page.wait_for_url("**/about/")
    visit(page, "about/")
    link(page, "/kontakt/").press("Enter")
    page.wait_for_url("**/kontakt/")
    visit(page, "kontakt/")
    check(page.locator('#contact-note').is_visible() and page.locator(
        'a[href^="mailto:"][aria-describedby="contact-note"]').is_visible(), "contact")
    visit(page, "fotografie/")
    visit(page, "architektur/")
    check(page.locator(".modes button:visible").count() == 6, "gallery modes")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in [(390, 844), (1440, 900)]:
            for scheme in ("light", "dark"):
                page = browser.new_page(viewport=dict(width=width, height=height),
                                        color_scheme=scheme, reduced_motion="reduce")
                exercise(page, width)
                page.close()
                print("PASS WX", width, scheme)
        browser.close()
