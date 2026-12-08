"""Aggregate raw records and regenerate charts with no network."""

import csv
import gzip
import json
import statistics
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

RESULT = Path(__file__).with_name("results")


def stats(rows):
    n = len(rows)
    decided = sum(r["model"] is not None for r in rows)
    solved = sum(r["correct"] for r in rows)
    return dict(
        n=n,
        decided=decided,
        correct=solved,
        wrong=decided - solved,
        accuracy=solved / n,
        coverage=decided / n,
        conditional=solved / decided if decided else None,
        mean_questions=statistics.mean(r["questions"] for r in rows),
        median_questions=statistics.median(r["questions"] for r in rows),
        entropy_drop=statistics.mean(r["entropy_drop"] for r in rows),
    )


def summarize():
    with gzip.open(RESULT / "raw.jsonl.gz", "rt") as f:
        rows = [json.loads(line) for line in f]
    known = [r for r in rows if r["rule"][0:2] in ("H0", "AS", "AL", "MU")]
    groups = defaultdict(list)
    for r in known:
        for key in ("all", str(r["noise"]), r["rule"]):
            groups[(r["policy"], key)].append(r)
    summary = {p: stats(g) for (p, k), g in groups.items() if k == "all"}
    ood = defaultdict(lambda: defaultdict(int))
    for r in rows:
        if r["rule"][0:2] not in ("H0", "AS", "AL", "MU"):
            ood[r["policy"] + "/" + r["rule"]][r["result"]] += 1
    (RESULT / "summary.json").write_text(
        json.dumps({"known": summary, "outside": ood}, indent=2) + "\n"
    )
    with (RESULT / "strata.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["policy", "stratum", *next(iter(summary.values()))]
        )
        writer.writeheader()
        for (p, k), g in groups.items():
            writer.writerow({"policy": p, "stratum": k, **stats(g)})
    # Accessible SVG line charts with scales, units, and exact source table.
    for metric, title, maximum in (
        ("accuracy", "Correct diagnoses / all known scenarios", 1),
        ("mean_questions", "Mean questions per attempt", 8),
    ):
        svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 325" role="img">',
            f'<title>{escape(title)}</title><rect width="660" height="325" fill="white"/>',
            f'<g font-family="sans-serif" fill="#182627"><text x="60" y="26" font-size="18">{title}</text>',
        ]
        for tick in range(5):
            y = 250 - tick * 48
            svg += [
                f'<path d="M60 {y}H550" stroke="#ccd5d5"/><text x="8" y="{y + 4}">{maximum * tick / 4:g}</text>'
            ]
        for noise in (0, 0.05, 0.1, 0.2, 0.3):
            svg.append(f'<text x="{60 + noise * 1500}" y="271">{noise:.0%}</text>')
        svg.append('<text x="240" y="304">Forced wrong-answer probability</text>')
        for i, (policy, color) in enumerate(
            (("adaptive", "#13725c"), ("random", "#b2531f"), ("fixed", "#355394"),
             ("elimination", "#773f88"))
        ):
            points = []
            for noise in (0, 0.05, 0.1, 0.2, 0.3):
                v = stats(groups[(policy, str(noise))])[metric]
                points.append(f"{60 + noise * 1500},{250 - v / maximum * 192:.2f}")
            svg.append(
                f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"/><text x="555" y="{70 + 24 * i}" fill="{color}">{policy}</text>'
            )
        (RESULT / (metric + ".svg")).write_text("".join(svg) + "</g></svg>\n")


if __name__ == "__main__":
    summarize()
