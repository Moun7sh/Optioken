"""Run against a disposable local server with the Playwright Python package."""

import os

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROME"))
    t = b.new_page(viewport={"width": 1400, "height": 1050})
    t.set_default_timeout(2200)
    errors = []
    t.on("pageerror", lambda e: errors.append(str(e)))
    t.on("pageerror", lambda e: print(e))
    t.goto("http://127.0.0.1:8000")
    click = t.click

    def shot(n):
        t.wait_for_timeout(350)
        t.screenshot(path=f"screens/{n}.png")

    assert t.inner_text("#spend") == "$1,520.00"
    shot("home")
    click("#catalog")
    t.fill("#query", "nonsense")
    assert "No models" in t.inner_text("#count")
    t.fill("#query", "")
    t.select_option("#provider", "Google")
    t.select_option("#sort", "2")
    shot("catalog")
    click("#results button")
    click("#store")
    t.fill("#titleBox", "Support")
    click("#nameForm button:last-child")
    click("#add")
    click("#items button")
    click("#confirmBox .outline")
    assert t.locator("#items section").count() == 2
    click("#library")
    click("#entries button")
    click("#proceed")
    t.wait_for_selector("#saved", state="hidden")
    t.reload()
    assert t.locator("#items section").count() == 1
    click("#theme")
    t.reload()
    assert t.locator("html.dark").count()
    shot("night")
    click("#theme")
    click("#example")
    click("#parse")
    click("#proceed")
    t.wait_for_selector("#msg:not(:empty)")
    assert "manually" in t.inner_text("#msg")
    t.route(
        "**/parse",
        lambda r: r.fulfill(
            json={
                "lines": [
                    dict(
                        model="GPT-6.3 Astra",
                        task="Chat",
                        input=2500,
                        output=450,
                        requests=40000,
                        requirement="Good enough",
                        repeated=40,
                        delay=0,
                        inferred=["input"],
                    )
                ]
            }
        ),
    )
    click("#parse")
    click("#proceed")
    t.wait_for_selector("#accept")
    assert t.inner_text("#spend") == "—"
    click("#accept")
    click("#generate")
    click("#proceed")
    t.wait_for_url("**/r/*")
    shot("result")
    with t.expect_download() as d:
        click("#export")
    assert '"1520.000000"' in d.value.path().read_text()
    t.evaluate('scrollTo({top:610,behavior:"instant"})')
    shot("options")
    t.emulate_media(media="print")
    assert not t.is_visible("#lead")
    t.emulate_media(media="screen")
    for url in [t.url, "http://127.0.0.1:8000"]:
        t.set_viewport_size({"width": 375, "height": 812})
        t.goto(url)
        assert t.evaluate("document.documentElement.scrollWidth<=375")
    shot("mobile")
    assert not errors
    b.close()
