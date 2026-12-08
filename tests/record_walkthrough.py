"""Record the real live workflow with a labeled scripted learner and English captions."""

import os
import json
from pathlib import Path
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright, expect
from backend.engine import admit
from scripted_learner import linked_name_answer


def caption(page, text, ms):
    page.evaluate(
        """text => {
        let n=document.querySelector('#recording-caption');
        if(!n){n=document.createElement('div');n.id='recording-caption';document.body.append(n);}
        Object.assign(n.style,{position:'fixed',bottom:'14px',left:'5%',maxWidth:'90%',padding:'12px 18px',
          background:'#e1f5ec',color:'#10251e',borderRadius:'7px',zIndex:99,font:'17px/1.4 sans-serif',
          boxShadow:'0 2px 14px #0008',pointerEvents:'none'});
        n.textContent=text;
    }""",
        text,
    )
    page.wait_for_timeout(ms)


def main():
    live = os.getenv("RECORD_LIVE") == "1"
    started_at = datetime.now(timezone.utc).isoformat()
    dest = Path("docs/evidence/v0.2")
    dest.mkdir(exist_ok=True)
    mode = "live" if live else "offline"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
        ctx = b.new_context(
            viewport={"width": 1440, "height": 960},
            record_video_dir=".local/recordings",
            record_video_size={"width": 1280, "height": 854},
        )
        page = ctx.new_page()
        page.set_default_timeout(100000)
        page.goto(os.environ["DEMO_URL"])
        caption(
            page,
            "A scripted learner expects two names to stay linked after reassignment. Can the debugger find its rule?",
            3500,
        )
        if live:
            page.get_by_role("button", name="Free diagnosis").click()
            page.get_by_label("Your understanding").fill(
                "After b = a, I believe reassigning b changes a too."
            )
        caption(
            page,
            "Live AI Mode: interpret this description and propose bounded experiments."
            if live
            else "Offline Demo Mode: the fixed library and interpreter evidence power this session.",
            3000,
        )
        with page.expect_response("**/api/session") as started:
            page.get_by_role("button", name="Start session").click()
        assert started.value.ok, started.value.status
        expect(page.get_by_role("heading", name="Predict the output")).to_be_visible(
            timeout=100000
        )
        last = started.value.json()["workspace"]
        visited = []
        while page.get_by_role("heading", name="Predict the output").count():
            src = "\n".join(page.locator(".line code").all_text_contents())
            visited.append(
                {
                    "source": src,
                    "origin": last["question"]["origin"],
                    "gain": last["gain"],
                }
            )
            page.screenshot(path=str(dest / f"{mode}-diagnosis.png"))
            caption(
                page,
                "The diagnosis engine ranks experiments by expected information gain. The scripted learner answers using its linked-name rule.",
                2600,
            )
            with page.expect_response("**/api/action") as reply:
                if live:
                    page.get_by_role(
                        "button", name=linked_name_answer(src), exact=True
                    ).click()
                else:
                    page.get_by_role("button", name="Use simulated prediction").click()
            last = reply.value.json()
            page.wait_for_function("!document.querySelector('section button:disabled')")
        expect(page.get_by_text("Permanently linked names", exact=True)).to_be_visible()
        caption(
            page,
            "The evidence supports a linked-name hypothesis. The witness compares the observed prediction with actual CPython output.",
            3200,
        )
        page.get_by_role("button", name="Play trace").click()
        caption(
            page,
            "Watch the name bindings. Rebinding one name leaves the other attached to the previous list.",
            3900,
        )
        page.get_by_label("Restate the corrected rule").fill(
            "Rebinding b changes only b. Mutating a shared list can be observed through either name."
        )
        caption(
            page,
            "A grounded repair links the rule to the trace. Restating it records the learner’s reflection.",
            3200,
        )
        page.get_by_role("button", name="Start transfer tests").click()
        for level, f in enumerate(
            ("transfer_basic", "transfer_order", "transfer_mixed"), 1
        ):
            caption(
                page,
                f"Transfer level {level} of 3. The scripted learner now applies Python’s binding rule to this fresh exercise.",
                2300,
            )
            with page.expect_response("**/api/action") as reply:
                page.get_by_role(
                    "button", name=admit(f, 14 + level)["actual"]["stdout"], exact=True
                ).click()
            last = reply.value.json()
        expect(page.get_by_text("Verified in Session", exact=True)).to_be_visible()
        page.get_by_text("Verified in Session", exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(dest / f"{mode}-report.png"))
        caption(
            page,
            "Verified in Session means the three recorded transfer predictions passed. It does not measure durable learning.",
            3900,
        )
        # Rows are read from the checked-in evaluation generated from raw records.
        results = json.loads(Path("benchmarks/results/summary.json").read_text())
        a, r = results["known"]["adaptive"], results["known"]["random"]
        caption(
            page,
            f"Across {a['n']:,} in-family synthetic cases, adaptive selection used {a['mean_questions']:.2f} questions on average. Random selection used {r['mean_questions']:.2f}.",
            4200,
        )
        mixed = results["outside"]["adaptive/MIXED"]["CONFIRMED"]
        caption(
            page,
            f"A failure worth inspecting: all {mixed} mixed-rule trials received a single diagnosis. The repository includes the raw records and reproducible benchmark.",
            4500,
        )
        if live:
            assert [(r["operation"], r["status"]) for r in last["ai"]] == [
                ("understand", "ok"),
                ("compose_v2", "ok"),
                ("explain", "ok"),
            ]
        else:
            assert not last["ai"]
        assert all(t["passed"] for t in last["tests"]) and len(last["tests"]) == 3
        page.get_by_role("button", name="Delete session & start again").click()
        expect(page.get_by_role("heading", name="Debug your thinking.")).to_be_visible()
        video = page.video
        ctx.close()
        video.save_as(str(dest / f"{mode}-walkthrough.webm"))
        receipt = {
            "url": os.environ["DEMO_URL"],
            "started_at": started_at,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "mode": mode,
            "learner": "scripted AL01",
            "questions": visited,
            "result": last["result"],
            "model": last["model"],
            "tests": last["tests"],
            "operations": last["ai"],
            "verification": last["verification"],
            "interpretation": last.get("interpretation"),
            "explanation": last.get("explanation"),
            "provider": last["provider"],
        }
        (dest / f"{mode}-browser.json").write_text(json.dumps(receipt, indent=2) + "\n")
        b.close()
        print("Saved actual browser recording.")


if __name__ == "__main__":
    main()
