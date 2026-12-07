"""Exercise a fresh anonymous browser against a Pages build, local or public."""

import os
from playwright.sync_api import sync_playwright, expect
from backend.engine import admit

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    page = browser.new_page()
    base = os.environ["DEMO_URL"]
    page.goto(base, wait_until="domcontentloaded")
    page.get_by_role("button", name="Start session").click()
    expect(page.get_by_role("heading", name="Predict the output")).to_be_visible(
        timeout=90000
    )
    for _ in range(8):
        button = page.get_by_role("button", name="Use simulated prediction")
        if not button.count():
            break
        before = page.locator(".record").count()
        button.click()
        expect(page.locator(".record")).to_have_count(before + 1)
    expect(page.get_by_text("Permanently linked names", exact=True)).to_be_visible()
    page.get_by_role("button", name="Start transfer tests").click()
    for level, f in enumerate(
        ("transfer_basic", "transfer_order", "transfer_mixed"), 1
    ):
        page.get_by_role(
            "button", name=admit(f, 14 + level)["actual"]["stdout"], exact=True
        ).click()
    expect(page.get_by_text("Verified in Session", exact=True)).to_be_visible()
    page.get_by_role("button", name="Delete session & start again").click()
    expect(page.get_by_role("heading", name="Debug your thinking.")).to_be_visible()
    assert not page.evaluate("sessionStorage.getItem('demo-state')")
    print("PASS anonymous public demo, through deletion:", base)
    browser.close()
