"""Opt-in synthetic live comparison; provider failures stay in the output."""

import json
from pathlib import Path

from backend import session, provider
from backend.engine import admit, information


def bank(s):
    gains = [information(s["prior"], admit(f, n)) for f, n in s["pool"].items()]
    return dict(
        families=len(gains),
        max_gain=max(gains),
        mean_gain=sum(gains) / len(gains),
        first_question=s["current"],
    )


def main():
    rows = []
    dest = Path("benchmarks/results/v0.2/composition-live.json")
    for text, scope, rule in (
        (
            "I think a full slice duplicates even the lists inside the original list.",
            "assignment_aliasing",
            "AL03",
        ),
        (
            "I think append returns the list that it just modified.",
            "list_mutation",
            "MU01",
        ),
        (
            "I think binding a second name copies the outer list but shares its contents.",
            "assignment_aliasing",
            "AS02",
        ),
    ):
        s = session.create("free", scope=scope)
        row = dict(input=text, expected_scope=scope, scripted_rule=rule, fixed=bank(s))
        rows.append(row)
        try:
            row["interpretation"] = provider.understand(s, text).model_dump()
            reference = session.create("free", scope=scope)
            row["slots"] = provider.generate_slots(reference, text).model_dump()
            row["slot_bank"] = bank(reference)
            row["slot_receipts"] = reference["llm"]
            provider.generate(s, text)
            row["proposals"] = s["generation_review"]
            row["augmented"] = bank(s)
            while s["phase"] == "DIAGNOSING":
                q = session.getq(s["current"])
                session.answer(s, q["id"], q["predictions"][rule])
            # This synthetic example exercises repair grounding, not independent
            # learner accuracy. The large offline benchmark has a separate oracle.
            row["decision"] = s["result"]
            if s["phase"] == "REPAIRING":
                provider.explain(s)
                row["witness"] = session.getq(s["witness"])["source"]
                row["repair"] = s["explanation"]
        except ValueError as exc:
            row["failure"] = str(exc)
        finally:
            row["receipts"] = s["llm"]
            dest.write_text(json.dumps(rows, indent=2) + "\n")
            print(scope, s["llm"][-1]["status"] if s["llm"] else "not run", flush=True)


if __name__ == "__main__":
    main()
