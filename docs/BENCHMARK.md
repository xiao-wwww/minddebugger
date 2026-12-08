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
| Hard elimination with singleton confirmation | 3,821 | 4,016 | 195 | 1.9642 |

Adaptive selection used 37.67% fewer questions on average than random on the paired known cohort. Conditional accuracy was 4,484/4,769 (94.02%). Abstentions remain in the 89.68% headline accuracy. At zero learner noise the adaptive policy correctly decided 1,000/1,000 cases in 2.10 questions on average. The engine kept its own error parameter at 10% throughout. Selection uses the same likelihood model as the update. All primary policies share priors, choices, eligible questions, fit and stopping. Hard elimination can lose all survivors on an error. When one survivor remains after the first answer, a fresh family can still falsify it. The corrected baseline chooses the unused family that separates the survivor from the most alternatives. Ties use source length and content ID. A contradiction eliminates the survivor, a skip consumes the usual question budget, and confirmation still requires two informative answers.

In v0.2.0 zero information gain prevented a second question for six noiseless misconception profiles. The old elimination policy recovered 1,505/5,000 known cases with 1,639 decisions, including 400/1,000 correct at zero noise. The corrected policy recovered 3,821/5,000 with 4,016 decisions, including 1,000/1,000 at zero noise. Of 27,500 matched records, 3,196 elimination records changed. All 22,000 records from the other four policies matched field for field, including answers, stops and abstentions. [Original raw cohort](../benchmarks/results/v0.2.0/raw.jsonl.gz) · [Original summary](../benchmarks/results/v0.2.0/summary.json)

Of 1,000 synthetic H00 cases with adaptive selection, 823 were correctly recognized, 96 received a misconception (9.6% of all H00 cases) and 81 were undecided. At forced-error rates of 0%, 5%, 10%, 20% and 30%, the counts of false diagnoses were 0, 10, 15, 30 and 41 respectively, each out of 200. Assignment contributed 39/500 and mutation 57/500. The learner samples uniformly from the other answers, including Other output, on an error. Inference assumes the same shape with a fixed 10% error probability. The distributions coincide at the 10% setting.

**Observed failure.** All 100 trials of the mixed recursive-copy learner received a unique registered misconception from the adaptive policy. The engine stopped before asking for the conflicting behavior. The distinguishable always-other learner produced UNKNOWN in 100/100 trials. A learner who only deviates on partial slices was observationally equivalent to H00 in this pool. Of 100 uniform guessers, 66 were assigned a specific misconception. These are important limits of the stopping and fit assumptions.

The deterministic cohort uses the curated library throughout. The live sample admitted 3/3 generated template instances from three existing families. Numeric slot variation added zero new structural families. That evaluation supports live interpretation, validated instantiation, and evidence-dependent repair. It supplies no measured advantage in model-recovery accuracy from generation.

**Separate live comparison.** Run `PYTHONPATH=. python benchmarks/live.py` with the opt-in AI settings. The LLM-only selector saw only the allowed program list, rule definitions and observations, with at most six questions and a final decision. It recovered H00, MU01, MU02 and MU03 on four ideal mutability cases in two questions each. The four independently labeled English mapping prompts matched 4/4, including clarification and unsupported cases. This small noiseless cohort is unsuitable for a headline comparison against the 5,000-case aggregate.

[Raw synthetic records](../benchmarks/results/raw.jsonl.gz) · [Counts and abstentions](../benchmarks/results/summary.json) · [Per-rule and noise strata](../benchmarks/results/strata.csv) · [Paired bootstrap interval](../benchmarks/results/paired.json) · [Live requests and outputs](../benchmarks/results/live.json)

![Known-model accuracy versus noise](../benchmarks/results/accuracy.svg)

![Mean questions versus noise](../benchmarks/results/mean_questions.svg)

## Competition enhancement: independent challenge experiment

The candidate policy asks for a new prediction before a provisional decision. It prioritizes families where the leading deviation is silent and another deviation that previously shared its effects is observable. Ties use behavioral novelty, information gain, program size and content ID. It sees model predictions and past questions only. Challenges share the eight-question ceiling. A contradicting answer updates the Bayesian posterior and prevents a unique decision on that attempt.

The calibrated candidates required one or two confirming challenges. The selection gate required unconditional accuracy and coverage each within three percentage points of the stable algorithm, lower mixed/guess unique rates, and fewer questions than matched random. Neither candidate passed calibration. The one-challenge result below is exploratory; production retains v0.1 inference. The held-out results were not used to revise the gates.

| Held-out metric | Stable adaptive | One challenge | One challenge, random initial selection |
|---|---:|---:|---:|
| Correct / 5,000 known | 4,468 (89.36%) | 3,942 (78.84%) | 3,563 (71.26%) |
| Unique / 5,000 known | 4,747 (94.94%) | 4,073 (81.46%) | 3,685 (73.70%) |
| Wrong / 5,000 known | 279 (5.58%) | 131 (2.62%) | 122 (2.44%) |
| Mean questions, known | 2.5698 | 3.5164 | 4.9446 |

Held-out mixed unique decisions fell from 200/200 to 100/200 and plausible-choice guesser unique decisions from 182/200 to 86/200. On the original cohort the original mixed learner still received 100/100 unique decisions, while uniform guesser unique decisions fell from 66/100 to 11/100. A confirm-or-abstain challenge costs substantial coverage under forced response noise. Separate composition fixtures and seed ranges are in the evaluator. Repeated noiseless trials do not represent independent human learners.

Run `python -m benchmarks.challenge_eval` from the root. All 16,500 unchanged adaptive, random and fixed reference attempts matched the original raw records, including observations. [Selection rules](../benchmarks/challenge_design.json) · [Counts](../benchmarks/results/v0.2/challenge-summary.json) · [Paired observations](../benchmarks/results/v0.2/challenge.jsonl.gz)
## Composed experiments on the competition branch

Three English scenarios supplied descriptions of nested slice copying, copying the outer list on assignment, and the return value of append. Each triggered four real Responses calls on the approved model: interpretation, the v1 slot generator, the composed generator and grounded repair. The synthetic answers followed a specified rule. All three descriptions mapped to their expected scope. The slot generator changed literals but added zero structures. The composed generator returned nine proposals, all nine executable, with seven distinct normalized structures overall. Three proposals earned admission across the sessions, adding two distinct prediction partitions. The retained experiments provided 0.856 and 1.450 bits of initial information gain. The best mutation split improved from 1.049 to 1.450 bits; the best assignment split stayed at 1.660. Inspect every proposal, rejection, receipt and repair in the [live records](../benchmarks/results/v0.2/composition-live.json).

We froze the retained programs and wrote independent expected responses for them. On 5,000 matched synthetic in-family cases, the fixed bank recovered 4,454 rules and made 4,728 unique declarations at 2.5854 questions on average. Augmenting it recovered 4,593 rules and made 4,844 unique declarations at 2.514 questions. These results are conditional on these generated programs, this response model and these two scopes. They estimate neither the typical yield of a fresh generation call nor human diagnostic accuracy. This cohort has its own response seeds. Compare the two arms within the cohort. Reproduce with `python -m benchmarks.frozen_compositions`. [Paired counts](../benchmarks/results/v0.2/composition-paired.json) · [Per-case records](../benchmarks/results/v0.2/composition-paired.jsonl.gz)
