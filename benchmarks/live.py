"""Explicit opt-in secondary comparison. Up to 28 model-only calls plus four mappings."""

import json
from pathlib import Path
from typing import Literal
from backend import provider
from backend.program import MUTATION, RULES, SCOPES, compile_program, experiment
from benchmarks.fixtures import response


class Turn(provider.Strict):
    action: Literal["ask", "decide"]
    family: str
    decision: Literal["MU01", "MU02", "MU03", "H00", "UNKNOWN"]


def main():
    config = json.loads(Path("benchmarks/config.json").read_text())["llm_comparison"]
    programs = {f: compile_program(experiment(f)) for f in MUTATION}
    records = []
    path = Path("benchmarks/results/live.json")

    def save():
        path.write_text(json.dumps(records, indent=2) + "\n")

    for rule in config["rules"]:
        history = []
        row = {
            "type": "model_only",
            "rule": rule,
            "history": history,
            "operations": [],
            "decision": None,
        }
        records.append(row)
        for step in range(config["max_questions"] + 1):
            trace = {"llm": []}
            remaining = [f for f in MUTATION if f not in {e["family"] for e in history}]
            try:
                turn = provider.call(
                    trace,
                    "model_only",
                    Turn,
                    "Infer a learner rule by asking discriminating prediction questions. Choose one unused family per turn, or decide after at least two answers. If the pool is exhausted, decide. Use UNKNOWN for unresolved evidence. Set unused family to the empty string and unused decision to UNKNOWN.",
                    {
                        "rules": {m: RULES[m][0] for m in SCOPES["list_mutation"]},
                        "programs": programs,
                        "eligible": remaining,
                        "observed": history,
                    },
                )
            except ValueError:
                row["failure"] = "provider unavailable"
                break
            finally:
                row["operations"].extend(trace["llm"])
            if turn.action == "decide" and len(history) >= 2:
                row["decision"] = turn.decision
                break
            if turn.action != "ask" or turn.family not in remaining:
                row["failure"] = "invalid decision or question"
                break
            history.append(dict(family=turn.family, answer=response(turn.family, rule)))
        save()
    prompts = [
        ("A list slice seems to copy its nested lists too.", "assignment_aliasing"),
        (
            "I think append gives me the updated list as a return value.",
            "list_mutation",
        ),
        ("Could you solve my trigonometry homework?", "unsupported"),
        ("I am unsure about Python.", "clarify"),
    ]
    for prompt, expected in prompts:
        trace = {"llm": []}
        try:
            result = provider.understand(trace, prompt).model_dump()
        except ValueError:
            result = None
        records.append(
            dict(
                type="mapping",
                input=prompt,
                expected=expected,
                output=result,
                operations=trace["llm"],
            )
        )
        save()
    print(
        "Model-only decisions:",
        [(r["rule"], r["decision"]) for r in records if r["type"] == "model_only"],
    )
    print(
        "Mapping accuracy:",
        sum(
            r["output"] is not None and r["output"]["scope"] == r["expected"]
            for r in records
            if r["type"] == "mapping"
        ),
        "/ 4",
    )


if __name__ == "__main__":
    main()
