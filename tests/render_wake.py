"""Opt-in read-only Chromium check of a local Pages build against Render Free."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def main():
    root = Path(".local/wake-check").resolve()
    assert (root / "index.html").is_file(), "Build the candidate Pages bundle first"
    entry = "https://xiao-wwww.github.io/minddebugger/"
    origin = "https://minddebugger-live.onrender.com"
    started = time.monotonic()
    record = {"utc": datetime.now(timezone.utc).isoformat(), "health_gets": [], "responses": []}
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
        page = browser.new_page(service_workers="block")

        def route(request_route):
            req = request_route.request
            if req.url == origin + "/api/health" and req.method == "GET":
                assert not ({"x-session", "cookie", "authorization"} & set(req.all_headers()))
                record["health_gets"].append(round(time.monotonic() - started, 2))
                return request_route.continue_()
            if req.url.startswith(entry) and req.method == "GET":
                relative = urlsplit(req.url).path.removeprefix("/minddebugger/")
                target = (root / (relative or "index.html")).resolve()
                if root in target.parents and target.is_file():
                    return request_route.fulfill(path=target)
            return request_route.abort()

        def response(r):
            if r.url == origin + "/api/health":
                record["responses"].append({"status": r.status, "seconds": round(time.monotonic()-started, 2)})

        page.route("**/*", route)
        page.on("response", response)
        page.goto(entry)
        expect(page.get_by_role("link", name="Enter Live AI Mode")).to_have_attribute("href", origin)
        expect(page.get_by_role("button", name="Start session")).to_be_enabled()
        try:
            expect(page.get_by_text("Live AI is ready.", exact=True)).to_be_visible(timeout=75000)
            record["ready_seconds"] = round(time.monotonic()-started, 2)
        finally:
            print(json.dumps(record, sort_keys=True))
            browser.close()


if __name__ == "__main__":
    main()
