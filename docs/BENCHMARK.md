# Synthetic evaluation v1

From the repository root run `python -m benchmarks.run` with a non-root Linux Python and libseccomp2. Run `python -m benchmarks.paired` for the paired interval. Both commands work offline. Rebuild the tables and charts alone with `python -m benchmarks.summarize`.

The frozen cohort used the M4 registry and the [configuration](../benchmarks/config.json). Five thousand in-family scenarios span two scopes, ten scope/rule combinations including H00 in each scope, five forced-error probabilities (0, 5, 10, 20 and 30 percent) and 100 trial seeds per cell. An additional 500 out-of-family, guessing and skip scenarios bring the total to 5,500. The five policies ran on every scenario, producing 27,500 attempts. A seeded draw per scenario and experiment makes answers comparable across policies. No live API was used in this cohort.

The learner reads a [hand-derived output table](../benchmarks/fixtures.py). Its decision function does not import the evaluator. An audit compared all 84 applicable rule/family cells with the independently executed registry and found zero discrepancies. The assessment uses a fixed closed question bank and held-out noise draws. It measures behavior within those families. It does not establish generalization to arbitrary Python or to new learner populations. Different seeds with zero noise repeat the same deterministic learner.

| Known-model cohort | Correct / 5,000 | Unique / 5,000 | Wrong / 5,000 | Mean questions |
|---|---:|---:|---:|---:|
| Expected information gain | 4,484 | 4,769 | 285 | 2.5668 |
| Seeded random | 4,175 | 4,516 | 341 | 4.1178 |
| Frozen order | 3,718 | 4,022 | 304 | 4.9304 |
| Without absolute-fit gate | 4,493 | 4,779 | 286 | 2.6022 |
| Hard elimination | 1,505 | 1,639 | 134 | 1.3582 |

Adaptive selection used 37.67% fewer questions on average than random on the paired known cohort. Conditional accuracy was 4,484/4,769 (94.02%). Abstentions remain in the 89.68% headline accuracy. At zero learner noise the adaptive policy correctly decided 1,000/1,000 cases in 2.10 questions on average. The engine kept its own error parameter at 10% throughout. Selection uses the same likelihood model as the update. All primary policies share priors, choices, eligible questions, fit and stopping. Hard elimination can lose all survivors on an error and can reach a point mass before the two-question minimum, producing abstention.

**Observed failure.** All 100 trials of the mixed recursive-copy learner received a unique registered misconception from the adaptive policy. The engine stopped before asking for the conflicting behavior. The distinguishable always-other learner produced UNKNOWN in 100/100 trials. A learner who only deviates on partial slices was observationally equivalent to H00 in this pool. Of 100 uniform guessers, 66 were assigned a specific misconception. These are important limits of the stopping and fit assumptions.

The deterministic cohort uses the curated library throughout. The live sample admitted 3/3 generated template instances from three existing families. Numeric slot variation added zero new structural families. That evaluation supports live interpretation, validated instantiation, and evidence-dependent repair. It supplies no measured advantage in model-recovery accuracy from generation.

**Separate live comparison.** Run `PYTHONPATH=. python benchmarks/live.py` with the opt-in AI settings. The LLM-only selector saw only the allowed program list, rule definitions and observations, with at most six questions and a final decision. It recovered H00, MU01, MU02 and MU03 on four ideal mutability cases in two questions each. The four independently labeled English mapping prompts matched 4/4, including clarification and unsupported cases. This small noiseless cohort is unsuitable for a headline comparison against the 5,000-case aggregate.

[Raw synthetic records](../benchmarks/results/raw.jsonl.gz) · [Counts and abstentions](../benchmarks/results/summary.json) · [Per-rule and noise strata](../benchmarks/results/strata.csv) · [Paired bootstrap interval](../benchmarks/results/paired.json) · [Live requests and outputs](../benchmarks/results/live.json)

![Known-model accuracy versus noise](../benchmarks/results/accuracy.svg)

![Mean questions versus noise](../benchmarks/results/mean_questions.svg)
