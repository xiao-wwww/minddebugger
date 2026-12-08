"""Opt-in live verification. Only synthetic input and sanitized outputs are saved."""

import json
from pathlib import Path
from backend import provider, session

s = session.create("free")
description = "After b = a, I think assigning a new list to b changes a too."
record = {"input": description}
try:
    mapped = provider.understand(s, description)
    record["understand"] = mapped.model_dump()
    assert mapped.scope == "assignment_aliasing"
    generated = provider.generate(s, description)
    record["generate"] = generated.model_dump()
    record["admission"] = s["generation_review"]
    assert len(record["admission"]) == len(generated.proposals)
    while s["phase"] == "DIAGNOSING":
        q = session.getq(s["current"])
        session.answer(s, q["id"], q["predictions"]["AL01"])
    record["synthetic_rule"] = s["model"]
    assert s["model"] == "AL01"
    record["rendered_repair"] = session.view(s)["explanation"]
    record["witness"] = s["witness"]
finally:
    record["operations"] = s["llm"]
    Path(".local/live-smoke.json").write_text(
        json.dumps(record, indent=2) + "\n"
    )
    print(json.dumps(s["llm"], indent=2))
