"""Opt-in live UI test using a synthetic AL01 learner and the public HTTP flow."""

import os
from playwright.sync_api import sync_playwright, expect
from backend.engine import admit
from scripted_learner import linked_name_answer

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_default_timeout(100000)
    page.goto(os.environ["DEMO_URL"])
    page.get_by_role("button", name="Free diagnosis").click()
    page.get_by_label("Your understanding").fill(
        "When b = a and I reassign b, I believe a changes too."
    )
    page.get_by_role("button", name="Start session").click()
    expect(page.get_by_role("heading", name="Predict the output")).to_be_visible(
        timeout=100000
    )
    page.screenshot(path="docs/evidence/v0.2/live-workspace.png")
    while page.get_by_role("heading", name="Predict the output").count():
        src = "\n".join(page.locator(".line code").all_text_contents())
        with page.expect_response("**/api/action"):
            page.get_by_role("button", name=linked_name_answer(src), exact=True).click()
        page.wait_for_function("!document.querySelector('section button:disabled')")
    expect(page.get_by_text("Permanently linked names", exact=True)).to_be_visible()
    page.get_by_role("button", name="Start transfer tests").click()
    for level, family in enumerate(
        ("transfer_basic", "transfer_order", "transfer_mixed"), 1
    ):
        with page.expect_response("**/api/action"):
            page.get_by_role(
                "button", name=admit(family, 14 + level)["actual"]["stdout"], exact=True
            ).click()
    expect(page.get_by_text("Verified in Session", exact=True)).to_be_visible()
    page.get_by_role("button", name="Delete session & start again").click()
    print("PASS live English input to verified transfer report")
    browser.close()
