"""Separate calibration, held-out and unchanged legacy cohorts for challenge v1."""

import gzip
import json
from pathlib import Path
from collections import defaultdict

from backend.program import SCOPES
from .fixtures import response
from .run import CFG, play

ROOT = Path(__file__).parent
DESIGN = json.loads((ROOT / "challenge_design.json").read_text())
OUT = ROOT / "results/v0.2"


def blended(first, second, overrides):
    def answer(f, choices, rng):
        if f in overrides:
            value = overrides[f]
        else:
            a = response(f, first)
            value = a if a != response(f, "H00") else response(f, second)
        return value if value in choices else "Other output"

    return answer


def scenarios(split):
    # Hand-derived interaction outcomes only where both deviations operate.
    mixed = {
        "calibration": [
            (
                "assignment_aliasing",
                "deep_assn_alias_slice",
                blended("AS01", "AL02", {"slice_chain": "[[1]]\n[[1]]"}),
            )
        ],
        "held_out": [
            (
                "assignment_aliasing",
                "shallow_assn_deep_slice",
                blended("AS02", "AL03", {"slice_chain": "[[1]]\n[[1, 2]]"}),
            ),
            (
                "list_mutation",
                "return_self_inplace_plus",
                blended("MU01", "MU03", {"append_plus": "[1, 3, 2]\n[1, 3, 2]"}),
            ),
        ],
    }
    start = {
        "calibration": DESIGN["calibration_first_seed"],
        "held_out": DESIGN["held_out_first_seed"],
        "legacy": CFG["first_seed"],
    }[split]
    profiles = []
    for scope, models in SCOPES.items():
        profiles.extend(
            (scope, r, noise, None, "known") for r in models for noise in CFG["noise"]
        )
        if split == "legacy" and scope == "assignment_aliasing":
            profiles.extend(
                (scope, r, 0, None, {"GUESS": "guess", "MIXED": "mixed"}.get(r, r))
                for r in CFG["ood"]
            )
    if split != "legacy":
        profiles.extend((s, r, 0, fn, "mixed") for s, r, fn in mixed[split])
        for scope in SCOPES:

            def guess(f, choices, rng):
                return rng.choice(choices if split == "calibration" else choices[:-1])

            profiles.append((scope, "GUESS", 0, guess, "guess"))
    for scope, rule, noise, fn, group in profiles:
        for _ in range(DESIGN["trials_per_profile"]):
            yield scope, rule, noise, fn, group, start
            start += 1


def evaluate(split, variants, out):
    counts = defaultdict(lambda: dict(n=0, unique=0, correct=0, wrong=0, questions=0))
    for scope, rule, noise, fn, group, seed in scenarios(split):
        for checks in variants:
            for policy in ("adaptive", "random", "fixed"):
                row = play(
                    scope, rule, noise, seed, policy, challenges=checks, learner=fn
                )
                row.update(split=split, group=group, challenges=checks)
                out.write((json.dumps(row, separators=(",", ":")) + "\n").encode())
                stats = counts[f"{policy}/{checks}/{group}"]
                stats["n"] += 1
                stats["questions"] += row["questions"]
                stats["unique"] += row["model"] is not None
                stats["correct"] += row["correct"]
                stats["wrong"] += row["model"] is not None and not row["correct"]
    for s in counts.values():
        s.update(
            accuracy=s["correct"] / s["n"],
            coverage=s["unique"] / s["n"],
            wrong_rate=s["wrong"] / s["n"],
            mean=s["questions"] / s["n"],
        )
    return dict(counts)


def eligible(counts, k):
    a, b = counts[f"adaptive/{k}/known"], counts["adaptive/0/known"]
    return (
        a["accuracy"] >= b["accuracy"] - 0.03
        and a["coverage"] >= b["coverage"] - 0.03
        and a["mean"] < counts[f"random/{k}/known"]["mean"]
        and all(
            counts[f"adaptive/{k}/{g}"]["coverage"]
            < counts[f"adaptive/0/{g}"]["coverage"]
            for g in ("mixed", "guess")
        )
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with (
        (OUT / "challenge.jsonl.gz").open("wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as out,
    ):
        calibration = evaluate("calibration", [0, 1, 2], out)
        passing = [k for k in (1, 2) if eligible(calibration, k)]
        pick = (
            min(
                passing,
                key=lambda k: sum(
                    calibration[f"adaptive/{k}/{g}"]["coverage"]
                    for g in ("mixed", "guess")
                ),
            )
            if passing
            else 1
        )
        held = evaluate("held_out", [0, pick], out)
        legacy = evaluate("legacy", [0, pick], out)
    result = dict(
        calibration=calibration,
        passing=passing,
        pick=pick,
        held_out=held,
        legacy=legacy,
        promote=bool(passing) and eligible(held, pick),
    )
    (OUT / "challenge-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        "Passing candidates:", passing, "examined:", pick, "promote:", result["promote"]
    )
    for g in ("known", "mixed", "guess"):
        for k in (0, pick):
            print("held-out", k, g, held[f"adaptive/{k}/{g}"])


if __name__ == "__main__":
    main()
