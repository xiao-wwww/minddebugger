"""Run against a local API serving the production bundle. Uses synthetic sessions."""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from backend.engine import admit
from backend.program import PROGRAMS

shots = Path(".local/browser-checks")
shots.mkdir(exist_ok=True, parents=True)
with sync_playwright() as driver:
    browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    for scenario in ("misconception", "correct", "skips"):
        page = browser.new_page(viewport={"width": 1440, "height": 920})
        page.goto(os.getenv("DEMO_URL", "http://127.0.0.1:8724"))
        page.get_by_role("button", name="Start session").click()
        expect(page.get_by_role("heading", name="Predict the output")).to_be_visible()
        for _ in range(8):
            if not page.get_by_role("heading", name="Predict the output").count():
                break
            if scenario == "skips":
                button = page.get_by_role("button", name="I don't know", exact=True)
            elif scenario == "misconception":
                page.screenshot(path=str(shots / "diagnosis.png"))
                button = page.get_by_role("button", name="Use simulated prediction")
            else:
                source = "\n".join(page.locator(".line code").all_text_contents())
                q = next(admit(f) for f in PROGRAMS if admit(f)["source"] == source)
                button = page.get_by_role(
                    "button", name=q["actual"]["stdout"], exact=True
                )
            with page.expect_response("**/api/action") as response:
                button.click()
            assert response.value.ok
            page.wait_for_function("!document.querySelector('section button:disabled')")
        if scenario == "misconception":
            expect(
                page.get_by_text("Permanently linked names", exact=True)
            ).to_be_visible()
            page.get_by_role("button", name="Next", exact=True).click()
            page.screenshot(path=str(shots / "trace.png"))
            page.get_by_label("Restate the corrected rule").fill(
                "Rebinding affects one name."
            )
            page.get_by_role("button", name="Start transfer tests").click()
            for level, family in enumerate(
                ("transfer_basic", "transfer_order", "transfer_mixed"), 1
            ):
                q = admit(family, 14 + level)
                with page.expect_response("**/api/action"):
                    page.get_by_role(
                        "button", name=q["actual"]["stdout"], exact=True
                    ).click()
            expect(page.get_by_text("Verified in Session", exact=True)).to_be_visible()
            page.screenshot(path=str(shots / "report.png"))
        else:
            expect(page.locator(".status")).to_have_text(
                "CORRECT" if scenario == "correct" else "INSUFFICIENT EVIDENCE"
            )
        page.get_by_role("button", name="Delete session & start again").click()
        expect(page.get_by_role("heading", name="Debug your thinking.")).to_be_visible()
        print("PASS", scenario, flush=True)
        page.close()
    browser.close()
