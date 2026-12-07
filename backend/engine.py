import json
import math
import os
import random
import subprocess
import sys
import threading
from functools import lru_cache
from pathlib import Path

from .program import (
    DIAGNOSTIC,
    MODELS,
    MUTATION_PROGRAMS,
    SCOPES,
    compile_program,
    experiment,
    identifier,
    predict,
)

OTHER = "Other output"
SKIP = "I don't know"
WORKERS = threading.BoundedSemaphore(2)


@lru_cache(maxsize=256)
def admit(family, seed=1):
    spec = experiment(family, seed)
    with WORKERS:
        run = subprocess.run(
            [
                sys.executable,
                "-IBS",
                str(Path(__file__).with_name("worker.py").resolve()),
                str(min(100, max(32, int(os.getenv("WORKER_MEMORY_MB", "100"))))),
            ],
            input=json.dumps(spec),
            capture_output=True,
            text=True,
            cwd="/",
            env={},
            timeout=min(3, max(0.1, float(os.getenv("WORKER_TIMEOUT_SECONDS", "3")))),
        )
    if run.returncode:
        raise RuntimeError("Restricted worker unavailable")
    actual = json.loads(run.stdout)
    models = (
        SCOPES["list_mutation"]
        if family in MUTATION_PROGRAMS or family.startswith("v2/list_mutation/")
        else MODELS
    )
    predictions = {m: predict(spec, m) for m in models}
    if predictions["H00"] != actual["stdout"]:
        raise ValueError("Interpreter disagreement")
    return dict(
        id=identifier(spec),
        spec=spec,
        source=compile_program(spec),
        predictions=predictions,
        actual=actual,
    )


def uniform(models=MODELS):
    return dict.fromkeys(models, 1 / len(models))


def entropy(weights):
    return -sum(p * math.log2(p) for p in weights.values() if p)


def alphabet(question, prior):
    return sorted({question["predictions"][m] for m in prior}) + [OTHER]


def condition(prior, predictions, answer, k, noise=0.1):
    if not 0 <= noise < 1 or k < 2:
        raise ValueError("Invalid response model")
    weights = {
        m: p * ((1 - noise) if predictions[m] == answer else noise / (k - 1))
        for m, p in prior.items()
    }
    mass = sum(weights.values())
    return mass, {m: value / mass for m, value in weights.items()} if mass else {}


def information(prior, question, noise=0.1):
    choices = alphabet(question, prior)
    if len(choices) < 3:
        return 0.0
    remaining = 0.0
    for answer in choices:
        mass, post = condition(
            prior, question["predictions"], answer, len(choices), noise
        )
        remaining += mass * entropy(post)
    return max(0.0, entropy(prior) - remaining)


def select(prior, pool, seen, policy="adaptive", seed=0):
    options = [
        (q, information(prior, q)) for q in pool if q["spec"]["family"] not in seen
    ]
    options = [(q, ig) for q, ig in options if ig > 1e-12]
    if not options:
        return None
    if policy == "random":
        return random.Random(f"{seed}/{len(seen)}").choice(options)
    if policy == "fixed":
        return options[0]
    return min(
        options,
        key=lambda item: (-round(item[1], 12), len(item[0]["source"]), item[0]["id"]),
    )


def assess(prior, mismatches, n, count, exhausted, fit_gate=True):
    fits = {
        m: sum(math.comb(n, k) * 0.1**k * 0.9 ** (n - k) for k in range(err, n + 1))
        for m, err in mismatches.items()
    }
    ranked = sorted(prior, key=prior.get, reverse=True)
    top, second = ranked[:2]
    if fit_gate and n >= 3 and max(fits.values()) < 0.025:
        return "UNKNOWN", None, fits
    if (
        n >= 2
        and prior[top] >= 0.9
        and prior[top] - prior[second] >= 0.3
        and (not fit_gate or fits[top] >= 0.025)
    ):
        return ("CORRECT" if top == "H00" else "CONFIRMED"), top, fits
    if count >= 8 or exhausted:
        return (
            ("AMBIGUOUS" if exhausted and n >= 2 else "INSUFFICIENT_EVIDENCE"),
            None,
            fits,
        )
    return "DIAGNOSING", None, fits


if __name__ == "__main__":
    pool = [admit(f) for f in DIAGNOSTIC]
    prior, seen = uniform(), []
    errors = dict.fromkeys(prior, 0)
    n = 0
    while len(seen) < 8:
        q, gain = select(prior, pool, seen)
        print(q["source"])
        choices = alphabet(q, prior) + [SKIP]
        for index, answer in enumerate(choices, 1):
            print(index, answer)
        answer = choices[int(input("Prediction number: ")) - 1]
        seen.append(q["spec"]["family"])
        if answer != SKIP:
            _, prior = condition(prior, q["predictions"], answer, len(choices) - 1)
            errors = {m: e + (q["predictions"][m] != answer) for m, e in errors.items()}
            n += 1
        status, model, _ = assess(
            prior, errors, n, len(seen), not select(prior, pool, seen)
        )
        if status != "DIAGNOSING":
            print(status, model or "")
            break
