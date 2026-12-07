"""Record the real live workflow with a labeled scripted learner and English captions."""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from backend.engine import admit
from backend.program import DIAGNOSTIC, compile_program, experiment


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
    with sync_playwright() as p:
        b = p.chromium.launch()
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
            "MindDebugger tests the rule behind a prediction. This recording uses a scripted learner and live OpenAI calls.",
            6000,
        )
        page.get_by_role("button", name="Free diagnosis").click()
        page.get_by_label("Your understanding").fill(
            "After b = a, I believe reassigning b changes a too."
        )
        caption(
            page,
            "First, the learner describes a rule in English. OpenAI maps it to a supported concept and proposes constrained experiments.",
            5000,
        )
        with page.expect_response("**/api/session") as started:
            page.get_by_role("button", name="Start session").click()
        assert started.value.ok, started.value.status
        expect(page.get_by_role("heading", name="Predict the output")).to_be_visible(
            timeout=100000
        )
        while page.get_by_role("heading", name="Predict the output").count():
            src = "\n".join(page.locator(".line code").all_text_contents())
            f, n = next(
                (f, n)
                for f in DIAGNOSTIC
                for n in range(1, 91)
                if compile_program(experiment(f, n)) == src
            )
            q = admit(f, n)
            caption(
                page,
                "The diagnosis engine ranks experiments by expected information gain. The scripted learner answers using its linked-name rule.",
                4500,
            )
            with page.expect_response("**/api/action"):
                page.get_by_role(
                    "button", name=q["predictions"]["AL01"], exact=True
                ).click()
            page.wait_for_function("!document.querySelector('section button:disabled')")
        expect(page.get_by_text("Permanently linked names", exact=True)).to_be_visible()
        caption(
            page,
            "The evidence supports a linked-name hypothesis. The witness compares the observed prediction with actual CPython output.",
            6000,
        )
        for _ in range(3):
            btn = page.get_by_role("button", name="Next", exact=True)
            if btn.is_enabled():
                btn.click()
            caption(
                page,
                "Follow the name bindings after each executed line. Rebinding one name leaves the other name attached to its previous list.",
                2800,
            )
        page.get_by_label("Restate the corrected rule").fill(
            "Rebinding b changes only b. Mutating a shared list can be observed through either name."
        )
        caption(
            page,
            "A grounded repair links the rule to the trace. Restating it records the learner’s reflection.",
            5000,
        )
        page.get_by_role("button", name="Start transfer tests").click()
        for level, f in enumerate(
            ("transfer_basic", "transfer_order", "transfer_mixed"), 1
        ):
            caption(
                page,
                f"Transfer level {level} of 3. The scripted learner now applies Python’s binding rule to this fresh exercise.",
                4500,
            )
            with page.expect_response("**/api/action"):
                page.get_by_role(
                    "button", name=admit(f, 14 + level)["actual"]["stdout"], exact=True
                ).click()
        expect(page.get_by_text("Verified in Session", exact=True)).to_be_visible()
        page.get_by_text("Verified in Session", exact=True).scroll_into_view_if_needed()
        caption(
            page,
            "Verified in Session means the three recorded transfer predictions passed. It does not measure durable learning.",
            7000,
        )
        # Rows are read from the checked-in evaluation generated from raw records.
        import json

        results = json.loads(Path("benchmarks/results/summary.json").read_text())
        a, r = results["known"]["adaptive"], results["known"]["random"]
        caption(
            page,
            f"Across {a['n']:,} in-family synthetic cases, adaptive selection used {a['mean_questions']:.2f} questions on average. Random selection used {r['mean_questions']:.2f}.",
            7000,
        )
        mixed = results["outside"]["adaptive/MIXED"]["CONFIRMED"]
        caption(
            page,
            f"A failure worth inspecting: all {mixed} mixed-rule trials received a single diagnosis. The repository includes the raw records and reproducible benchmark.",
            7000,
        )
        page.get_by_role("button", name="Delete session & start again").click()
        video = page.video
        ctx.close()
        video.save_as("docs/evidence/walkthrough.webm")
        b.close()
        print("Saved actual browser recording.")


if __name__ == "__main__":
    main()
