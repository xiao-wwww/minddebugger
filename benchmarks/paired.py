"""Paired scenario bootstrap for the mean question difference within the fixed cohort."""

import gzip, json, random, statistics
from pathlib import Path

d = Path(__file__).with_name("results")
pairs = {}
with gzip.open(d / "raw.jsonl.gz", "rt") as f:
    for line in f:
        row = json.loads(line)
        if row["rule"][:2] in ("AS", "AL", "MU", "H0") and row["policy"] in (
            "adaptive",
            "random",
        ):
            pairs.setdefault(row["seed"], {})[row["policy"]] = row["questions"]
delta = [v["random"] - v["adaptive"] for v in pairs.values()]
rng = random.Random(2101)
boots = sorted(sum(rng.choices(delta, k=len(delta))) / len(delta) for _ in range(1000))
result = dict(
    pairs=len(delta),
    mean_fewer=statistics.mean(delta),
    percentile95=[boots[24], boots[974]],
    replicates=1000,
)
(d / "paired.json").write_text(json.dumps(result, indent=2) + "\n")
print(result)
