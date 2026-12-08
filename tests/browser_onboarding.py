"""Exercise first-run, missing-provider recovery, and accessible trace playback."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


with sync_playwright() as driver:
    browser=driver.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    for width in (1440,390):
        page=browser.new_page(viewport={"width":width,"height":850})
        page.goto(os.environ["DEMO_URL"])
        expect(page.get_by_text("Native Demo",exact=True)).to_be_visible()
        page.get_by_role("button",name="Free diagnosis").click()
        expect(page.get_by_role("button",name="Start session")).to_be_disabled()
        page.get_by_role("button",name="Use an example rule").press("Enter")
        page.get_by_role("button",name="Start session").click()
        expect(page.get_by_role("alert")).to_contain_text("unavailable")
        page.get_by_role("button",name="Dismiss & refresh").click()
        page.get_by_role("button",name="Interactive demo").click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        root=Path(".local/browser-checks")
        root.mkdir(exist_ok=True, parents=True)
        page.screenshot(path=str(root/f"entry-{width}.png"),full_page=True)
        page.get_by_role("button",name="Start session").click()
        expect(page.get_by_role("heading",name="Predict the output")).to_be_visible()
        for _ in range(8):
            button=page.get_by_role("button",name="Use simulated prediction")
            if not button.count():
                break
            before=page.locator(".record").count()
            button.click()
            expect(page.locator(".record")).to_have_count(before+1)
        page.get_by_role("button",name="Play trace").click()
        expect(page.get_by_text("Step 2 of",exact=False)).to_be_visible()
        page.get_by_role("button",name="Pause",exact=True).click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=str(root/f"repair-{width}.png"),full_page=True)
        page.close()
        print("PASS onboarding, fallback and replay", width)
    browser.close()
