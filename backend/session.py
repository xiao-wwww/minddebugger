"""Deterministic, JSON-serializable session transitions and phase-specific views."""

import random
import secrets
from datetime import datetime, timezone

from .engine import (
    OTHER,
    SKIP,
    admit,
    alphabet,
    assess,
    condition,
    entropy,
    select,
    uniform,
)
from .program import POOLS, SCOPES, RULES


def now():
    return datetime.now(timezone.utc).isoformat()


def create(mode, seed=1, scope="assignment_aliasing"):
    models = SCOPES[scope]
    s = dict(
        id=secrets.token_hex(8),
        created=now(),
        mode=mode,
        provider="Curated library",
        scope=scope,
        revision=0,
        phase="DIAGNOSING",
        result=None,
        model=None,
        prior=uniform(models),
        errors=dict.fromkeys(models, 0),
        fits=dict.fromkeys(models, 1.0),
        events=[],
        repairs=[],
        tests=[],
        attempts=0,
        seed=seed,
        pool={f: seed for f in POOLS[scope]},
        current=None,
        gain=0,
        reason="",
        llm=[],
        restatement="",
    )
    advance(s)
    return s


def getq(ref):
    return admit(ref["family"], ref["seed"])


def advance(s):
    seen = [e["spec"]["family"] for e in s["events"]]
    pool = [admit(f, seed) for f, seed in s["pool"].items()]
    selection = select(s["prior"], pool, seen)
    n = sum(e["answer"] != SKIP for e in s["events"])
    result, model, fits = assess(s["prior"], s["errors"], n, len(seen), not selection)
    s.update(result=result, model=model, fits=fits)
    if result == "DIAGNOSING":
        q, ig = selection
        s.update(current=q["spec"], gain=ig)
    else:
        s.update(
            phase="REPAIRING" if model and model != "H00" else "COMPLETED", current=None
        )
        s["reason"] = {
            "CONFIRMED": "Posterior, margin, evidence and fit gates passed.",
            "CORRECT": "Evidence supports Python semantics in the tested scope.",
            "UNKNOWN": "All registered rules fit the observed answers poorly.",
            "AMBIGUOUS": "Available evidence leaves competing rules.",
            "INSUFFICIENT_EVIDENCE": "The question budget ended without enough evidence.",
        }[result]
        if result == "CONFIRMED":
            candidates = [
                e
                for e in s["events"]
                if e["answer"]
                == getq(e["spec"])["predictions"][model]
                != getq(e["spec"])["actual"]["stdout"]
            ]
            if candidates:
                s["witness"] = min(
                    candidates, key=lambda e: len(getq(e["spec"])["source"])
                )["spec"]
            else:
                s["witness"] = min(
                    (
                        q
                        for q in pool
                        if q["predictions"][model] != q["actual"]["stdout"]
                    ),
                    key=lambda q: len(q["source"]),
                )["spec"]


def choices(q, s):
    values = alphabet(q, s["prior"])[:-1]
    random.Random(s["id"] + q["id"]).shuffle(values)
    return values + [OTHER, SKIP]


def answer(s, question_id, value, simulate=False):
    if s["phase"] not in ("DIAGNOSING", "VERIFYING"):
        raise ValueError("There is no open question.")
    q = getq(s["current"])
    if q["id"] != question_id:
        raise ValueError("This question has expired.")
    if simulate:
        if s["mode"] != "demo" or s["phase"] != "DIAGNOSING":
            raise ValueError("Simulation is available only during demo diagnosis.")
        value = q["predictions"]["AL01"]
    if value not in choices(q, s):
        raise ValueError("Select an available answer.")
    if s["phase"] == "VERIFYING":
        level = len([t for t in s["tests"] if t["attempt"] == s["attempts"]]) + 1
        correct = q["actual"]["stdout"]
        s["tests"].append(
            dict(
                level=level,
                attempt=s["attempts"],
                spec=q["spec"],
                id=q["id"],
                answer=value,
                expected=correct,
                passed=value == correct,
            )
        )
        if level == 3:
            s.update(phase="COMPLETED", current=None)
        else:
            transfer(s, level + 1)
        return
    before = s["prior"].copy()
    if value != SKIP:
        _, s["prior"] = condition(
            before, q["predictions"], value, len(alphabet(q, before))
        )
        s["errors"] = {
            m: e + (q["predictions"][m] != value) for m, e in s["errors"].items()
        }
    s["events"].append(
        dict(
            id=q["id"],
            spec=q["spec"],
            answer=value,
            simulated=simulate,
            at=now(),
            before=before,
            after=s["prior"].copy(),
            gain=s["gain"],
            alphabet=alphabet(q, before),
            likelihood_noise=0.10,
            phase_before="DIAGNOSING",
            provenance="llm_composed"
            if q["spec"]["version"] == 2
            else "llm_template_instantiated"
            if q["id"] in s.get("generated", {}).values()
            else "curated",
            selection="Maximum expected information gain; ties use source length then content ID.",
        )
    )
    advance(s)
    s["events"][-1].update(
        phase_after=s["phase"], fit=s["fits"].copy(), outcome=s["result"]
    )


def transfer(s, level):
    # Different seeds across attempts, and held-out structural families.
    families = {
        "AS01": "transfer_deep",
        "AS02": "transfer_shallow",
        "AL01": "transfer_basic",
        "AL02": "transfer_slice",
        "AL03": "transfer_nested_slice",
    }
    if s.get("scope") == "list_mutation":
        basic = "transfer_concat" if s["model"] == "MU03" else "transfer_return"
        family = (basic, "transfer_mut_order", "transfer_mut_combined")[level - 1]
    else:
        model = s["model"]
        order = {
            "AL02": "transfer_slice_order",
            "AL03": "transfer_slice_order",
            "AS02": "transfer_assign_order",
        }.get(model, "transfer_order")
        combined = "transfer_assign_slice" if model == "AS02" else "transfer_mixed"
        family = (families[model], order, combined)[level - 1]
    seed = 10 + s["attempts"] * 4 + level + (25 if s.get("previous_attempt") else 0)
    s["current"] = admit(family, seed)["spec"]


def retry(s):
    finals = [t["passed"] for t in s["tests"] if t["attempt"] == s["attempts"]]
    if (s["phase"] != "COMPLETED" or s["result"] != "CONFIRMED"
            or s["attempts"] >= 2 or finals == [True] * 3):
        raise ValueError("There is no transfer attempt to retry.")
    s.update(phase="REPAIRING", current=None)


def repair(s, text):
    if (
        s["phase"] != "REPAIRING"
        or s["result"] != "CONFIRMED"
        or s["attempts"] >= 2
    ):
        raise ValueError("Repair is unavailable in this phase.")
    s.update(phase="VERIFYING", attempts=s["attempts"] + 1, restatement=text)
    s["repairs"].append(dict(at=now(), text=text))
    transfer(s, 1)


def stop(s):
    if s["phase"] == "COMPLETED":
        return
    if s["phase"] == "DIAGNOSING":
        s.update(
            result="INSUFFICIENT_EVIDENCE", reason="The learner ended this attempt."
        )
    s.update(phase="COMPLETED", current=None)


def restart(s):
    if s["phase"] != "COMPLETED" or s.get("previous_attempt"):
        raise ValueError("A fresh diagnosis is available once after ending an attempt.")
    old = view(s)
    fresh = create(s["mode"], seed=2, scope=s.get("scope", "assignment_aliasing"))
    fresh.update(
        id=s["id"],
        created=s["created"],
        revision=s["revision"],
        previous_attempt=old,
        llm=s["llm"],
        provider="Fresh diagnosis · curated library",
    )
    s.clear()
    s.update(fresh)


def view(s):
    out = {
        k: s[k]
        for k in ("id", "mode", "phase", "revision", "created", "provider", "attempts")
    }
    out["attempt"] = 2 if s.get("previous_attempt") else 1
    out.update(
        candidate_count=len(s["prior"]),
        count=len(s["events"]),
        uncertainty=entropy(s["prior"]),
        history=[
            dict(id=e["id"], answer=e["answer"], simulated=e["simulated"])
            for e in s["events"]
        ],
        budget=8,
        tests=s["tests"],
        ai=s["llm"],
    )
    if s["current"]:
        q = getq(s["current"])
        origin = (
            "OpenAI composed experiment"
            if q["spec"]["version"] == 2
            else "OpenAI template instance"
            if q["id"] in s.get("generated", {}).values()
            else "Curated library"
        )
        out["question"] = dict(
            id=q["id"], source=q["source"], choices=choices(q, s), origin=origin
        )
        if s["phase"] == "DIAGNOSING":
            out["gain"] = s["gain"]
    if s["phase"] != "DIAGNOSING":
        out["previous_attempt"] = s.get("previous_attempt")
        out.update(
            result=s["result"],
            scope=s.get("scope", "assignment_aliasing"),
            interpretation=s.get("interpretation"),
            repair_attempts=s["repairs"],
            model=s["model"],
            reason=s["reason"],
            posterior=s["prior"],
            hypothesis_names={m: RULES[m][0] for m in s["prior"]},
            fit=s["fits"],
            events=s["events"],
            restatement=s["restatement"],
            registry="1",
            dsl="1,2" if any(f.startswith("v2/") for f in s["pool"]) else "1",
            evidence=[
                dict(id=e["id"], predictions=getq(e["spec"])["predictions"])
                for e in s["events"]
            ],
        )
        finals = [v["passed"] for v in s["tests"] if v["attempt"] == s["attempts"]]
        out["verification"] = (
            "Verified in Session"
            if finals == [True] * 3
            else "Transfer incomplete"
            if len(finals) < 3
            else "Transfer needs practice"
        )
        if s.get("witness"):
            w = getq(s["witness"])
            observed = next(
                (e["answer"] for e in s["events"] if e["id"] == w["id"]), None
            )
            out["witness"] = dict(
                source=w["source"],
                actual=w["actual"],
                prediction=w["predictions"][s["model"]],
                id=w["id"],
                observed=observed,
            )
            out["rule"], out["patch"] = RULES[s["model"]]
            prompt = {
                "AS01": "Does name-to-name assignment duplicate any list in this program?",
                "AS02": "Why is an outer-list change visible through the other name?",
                "AL01": "Which name keeps its previous binding after reassignment?",
                "AL02": "Which outer list changes after the full slice?",
                "AL03": "Through which outer lists can you see the nested mutation?",
                "MU01": "What value does the append call return?",
                "MU02": "What happens to the receiver, and what does append return?",
                "MU03": "Which list holds the result of addition, and what happens to the left operand?",
            }[s["model"]]
            out["explanation"] = f"CPython printed {w['actual']['stdout']}. {prompt}"
    return out
