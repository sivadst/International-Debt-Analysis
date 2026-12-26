"""Run after starting Streamlit on localhost. Requires Chrome and Playwright."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.getenv("APP_URL", "http://127.0.0.1:8765/")
PAGES = ["", "country", "compare", "indicator", "region", "sql", "quality"]
OUT = Path("docs/screens")
OUT.mkdir(parents=True, exist_ok=True)


def check(page, path, small):
    if path:
        page.locator(f'a[href$="/{path}"]').first.evaluate("link => link.click()")
        page.wait_for_url(BASE + path)
        page.wait_for_timeout(900)
    else:
        page.goto(BASE)
    page.get_by_role("heading", level=1).first.wait_for(timeout=40000)
    page.locator('[data-testid="stDownloadButton"] button').first.wait_for(
        timeout=30000
    )
    page.wait_for_timeout(900)
    assert not page.locator('[data-testid="stException"]').count()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1")
    for chart in page.locator(".js-plotly-plot").all():
        assert chart.locator("svg.main-svg").count()
    if not path:
        page.locator("canvas.marks,svg.marks").first.wait_for(timeout=15000)
    if not small:
        for button in page.locator('[data-testid="stDownloadButton"] button').all():
            with page.expect_download(timeout=8000) as event:
                button.click()
            item = event.value
            assert item.path().stat().st_size > 10
            print("CSV", item.suggested_filename, flush=True)
        page.locator('[data-testid="stMain"]').evaluate("el => el.scrollTo(0,0)")
    page.wait_for_timeout(300)
    if not small or not path:
        page.screenshot(
            path=OUT / (("mobile" if small else path or "overview") + ".png")
        )
    print(
        path or "overview",
        page.viewport_size,
        page.locator("h1").first.inner_text(),
        flush=True,
    )


with sync_playwright() as runner:
    browser = runner.chromium.launch(channel="chrome", headless=True)
    for small in [False, True]:
        page = browser.new_page(
            viewport={"width": 390, "height": 844}
            if small
            else {"width": 1440, "height": 960}
        )
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "console",
            lambda msg: print(msg.text[:250]) if msg.type == "error" else None,
        )
        for path in PAGES:
            try:
                check(page, path, small)
            except Exception:
                print(page.locator("body").inner_text()[:900], errors)
                page.screenshot(path="browser-error.png")
                raise
        assert not errors, errors
        page.close()
    browser.close()
