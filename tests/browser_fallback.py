"""Inject health and quota failures in Chromium. These checks never contact OpenAI."""

import os
from playwright.sync_api import expect, sync_playwright


def check_native(browser, url):
    page = browser.new_page()
    page.route(
        "**/api/health",
        lambda r: r.fulfill(
            json={"ready": True, "public_live": True, "live_configured": True}
        ),
    )
    page.route(
        "**/api/session",
        lambda r: r.fulfill(status=503, json={"detail": "Live quota unavailable"}),
    )
    offline = "https://xiao-wwww.github.io/minddebugger/?offline=1"
    page.route(offline, lambda r: r.fulfill(body="Offline destination reached"))
    page.goto(url)
    expect(page.get_by_label("Your understanding")).to_be_visible()
    page.get_by_role("button", name="Use an example rule").click()
    page.get_by_role("button", name="Start session").click()
    expect(page).to_have_url(offline)
    page.close()
    print("PASS native budget failure navigates to the offline entry")
    page = browser.new_page()
    page.add_init_script("sessionStorage.setItem('session','local-fixture')")
    page.route("**/api/health", lambda r: r.fulfill(json={"ready":True,"public_live":True,"live_configured":True}))
    page.route("**/api/session", lambda r: r.fulfill(json={
        "id":"local","mode":"free","phase":"DIAGNOSING","provider":"OpenAI interpretation",
        "revision":1,"created":"","attempt":1,"attempts":0,"count":0,"history":[],"tests":[],
        "candidate_count":4,"uncertainty":2,"question":{"id":"q","source":"print(a)",
        "choices":["[1]"],"origin":"Curated library"}
    }))
    page.route("**/api/action", lambda r: r.fulfill(status=429,json={"detail":"Temporarily limited."}))
    page.goto(url)
    page.get_by_role("button", name="[1]", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("wait")
    expect(page.get_by_role("heading", name="Predict the output")).to_be_visible()
    assert page.evaluate("sessionStorage.getItem('session')") == "local-fixture"
    page.close()


def check_pages(browser, url):
    origin = "https://review-fixture.invalid"
    for state in ("ready", "disabled", "unreachable", "sleeping"):
        page = browser.new_page()
        seen = []
        if state == "sleeping":
            page.clock.install()

        def respond(route):
            seen.append(route.request.method)
            assert not (
                {"authorization", "x-session", "cookie"} & set(route.request.headers)
            )
            if state == "sleeping" and len(seen) == 1:
                return
            if state == "unreachable":
                route.abort()
            else:
                route.fulfill(
                    json={
                        "ready": True,
                        "public_live": True,
                        "live_configured": state in ("ready", "sleeping"),
                    }
                )

        page.route(origin + "/api/health", respond)
        with page.expect_request(origin + "/api/health"):
            page.goto(url)
        link = page.get_by_role("link", name="Enter Live AI Mode")
        expect(link).to_have_attribute("href", origin)
        expect(page.get_by_role("button", name="Start session")).to_be_enabled()
        expect(page.get_by_text("Offline Demo Mode", exact=True)).to_be_visible()
        if state == "ready":
            expect(page.get_by_role("status")).to_contain_text("ready")
        elif state == "disabled":
            expect(page.get_by_role("status")).to_contain_text("unavailable")
        if state == "sleeping":
            page.clock.run_for(4100)
            with page.expect_request(origin + "/api/health"):
                page.clock.run_for(1600)
            expect(page.get_by_role("status")).to_contain_text("ready")
            assert seen == ["GET", "GET"]
        else:
            assert seen[0] == "GET"
        page.close()
        print("PASS Pages discovery:", state)


with sync_playwright() as driver:
    browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    if url := os.getenv("FALLBACK_NATIVE_URL"):
        check_native(browser, url)
    if url := os.getenv("FALLBACK_PAGES_URL"):
        check_pages(browser, url)
    browser.close()
