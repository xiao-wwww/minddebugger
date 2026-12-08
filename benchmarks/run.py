"""Run offline paired policies using independent answers, then rebuild summaries."""

import gzip
import json
import random
from pathlib import Path
from functools import lru_cache

from backend.engine import (
    SKIP,
    admit,
    alphabet,
    assess,
    condition,
    entropy,
    select,
    uniform,
)
from backend.program import POOLS, SCOPES
from .fixtures import response

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "config.json").read_text())
RESULT = ROOT / "results"


@lru_cache(maxsize=65536)
def choose(scope, weights, seen, policy, seed):
    p = dict(zip(SCOPES[scope], weights))
    pool = [admit(f) for f in POOLS[scope]]
    return select(p, pool, seen, policy, seed)


def play(scope, rule, noise, seed, policy, *, challenges=0, learner=None):
    p = uniform(SCOPES[scope])
    mismatches = dict.fromkeys(p, 0)
    initial = entropy(p)
    log = []
    seen = []
    n = 0
    passed_challenges = 0
    challenge_leader = None
    while True:
        method = policy if policy in ("random", "fixed") else "adaptive"
        selection = choose(
            scope,
            tuple(p.values()),
            tuple(sorted(seen)),
            method,
            seed if method == "random" else 0,
        )
        # A point mass has no information gain, but another answer can still
        # falsify its sole survivor. Use only observable predictions to pick it.
        if policy == "elimination" and not selection and n < CFG["min_evidence"]:
            survivors = [m for m, weight in p.items() if weight]
            if len(survivors) == 1:
                remaining = [admit(f) for f in POOLS[scope] if f not in seen]
                leader = survivors[0]
                def alternatives(q):
                    return sum(v != q["predictions"][leader] for v in q["predictions"].values())
                viable = [q for q in remaining if alternatives(q)]
                if viable:
                    q = min(viable, key=lambda q: (-alternatives(q), len(q["source"]), q["id"]))
                    selection = q, 0.0
        status, model, _ = assess(
            p, mismatches, n, len(seen), not selection, policy != "no_fit"
        )
        checking = False
        if challenges and model is not None:
            if challenge_leader != model:
                passed_challenges = 0
            challenge_leader = model
            if passed_challenges < challenges:
                from .challenge_policy import challenge_question

                selection = challenge_question(
                    p, [admit(f) for f in POOLS[scope]], seen, model
                )
                if not selection or len(seen) >= CFG["max_questions"]:
                    status, model = "INSUFFICIENT_EVIDENCE", None
                    break
                checking = True
        if status != "DIAGNOSING" and not checking:
            break
        q, ig = selection
        f = q["spec"]["family"]
        seen.append(f)
        # Independent deterministic draw per scenario and family, shared by policies.
        rng = random.Random(f"{seed}/{f}")
        choices = alphabet(q, p)
        a = response(f, rule)
        if learner is not None:
            a = learner(f, choices, rng)
        elif rule == "SKIP":
            a = SKIP
        elif rule == "GUESS":
            a = rng.choice(choices)
        elif rng.random() < noise:
            a = rng.choice([v for v in choices if v != a])
        log.append([f, a, round(ig, 6), round(entropy(p), 6)])
        if a == SKIP:
            continue
        n += 1
        pred = q["predictions"]
        mismatches = {m: e + (pred[m] != a) for m, e in mismatches.items()}
        if policy == "elimination":
            survivors = [m for m in p if mismatches[m] == 0]
            if not survivors:
                status, model = "UNKNOWN", None
                break
            p = {m: float(m in survivors) / len(survivors) for m in p}
        else:
            _, p = condition(p, pred, a, len(choices))
        if checking:
            if pred[challenge_leader] != a:
                status, model, _ = assess(p, mismatches, n, len(seen), False)
                if status != "UNKNOWN":
                    status, model = "AMBIGUOUS", None
                break
            passed_challenges += 1
    return dict(
        scope=scope,
        rule=rule,
        noise=noise,
        seed=seed,
        policy=policy,
        result=status,
        model=model,
        questions=len(seen),
        correct=(model == rule),
        entropy_drop=initial - entropy(p),
        events=log,
    )


def main():
    RESULT.mkdir(exist_ok=True)
    count = 0
    with (RESULT / "raw.jsonl.gz").open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as out:
            for scope, models in SCOPES.items():
                profiles = [(r, noise) for r in models for noise in CFG["noise"]]
                if scope == "assignment_aliasing":
                    profiles.extend((r, 0) for r in CFG["ood"])
                for rule, noise in profiles:
                    for rep in range(CFG["replicates"]):
                        seed = CFG["first_seed"] + count
                        count += 1
                        for policy in CFG["policies"]:
                            row = play(scope, rule, noise, seed, policy)
                            out.write(
                                (json.dumps(row, separators=(",", ":")) + "\n").encode()
                            )
    from .summarize import summarize

    summarize()
    print(count, "scenarios;", count * len(CFG["policies"]), "policy runs")


if __name__ == "__main__":
    main()
