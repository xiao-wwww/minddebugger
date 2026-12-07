# MindDebugger — Human Mental Model Debugger

## Elevator pitch

Two learners can predict the same wrong output for different reasons. MindDebugger asks Python questions that separate competing explanations, shows where a prediction diverged from execution and checks the corrected rule on fresh examples.

## Inspiration and intended users

A novice can memorize that variables “refer to objects” and still expect two names to remain linked after reassignment. A single wrong answer tells a teacher little about the rule the learner applied. We designed a debugger for those rules, with a hypothesis, a separating test, an execution witness and a regression check.

## What a visitor can try

In the public simulation, select **Start session** and choose **Use simulated prediction** to follow a learner who treats two names as permanently linked. Inspect how the names point to different lists after a rebind. Restate a corrected rule and answer three new exercises. Visitors can give different predictions or skip and receive a different evidence report. The native edition also accepts an English description and uses live AI.

[Try the public demo](https://xiao-wwww.github.io/minddebugger/) · [Public source](https://github.com/xiao-wwww/minddebugger) · [Actual recorded walkthrough](evidence/walkthrough.webm)

## How it works

GPT-6.2 Sol interprets a description, proposes schema-constrained template instances and selects relevant verified repair facts. The service validates each program, executes it in a restricted CPython worker and checks predictions made by each registered rule. The next question maximizes expected information gain. Bayesian updates and an independent mismatch check can lead to a supported rule, correct-in-scope result or abstention. FastAPI, SQLite, React and TypeScript implement the native workspace. Pyodide runs the Python controller for the public curated simulation.

[Representative AI inputs and outputs](evidence/live.json) · [Architecture and related work](ARCHITECTURE.md) · [AI disclosure](AI_USAGE.md)

## What we tested and learned

Across 5,000 in-family synthetic scenarios the adaptive method identified the correct rule 4,484 times, averaging 2.57 questions. Random selection solved 4,175 on the same cohort and averaged 4.12. A separate 500 scenarios exercised guessing, skips, out-of-family and mixed behavior. These results describe an engineered simulation. A concrete failure occurred in all 100 mixed recursive-copy trials: the selected questions supported only one component before stopping. Human studies and better mixed-rule evidence are future work.

[Evaluation, raw data and uncertainty](BENCHMARK.md) · [Scope and limitations](LIMITATIONS.md)

## Entrant and sources

Individual entrant: product direction, core architectural decisions and competition requirements. Codex assisted with specification and implementation, tests, benchmark tooling, documentation and release work. The project was built during the event using pre-existing languages, libraries and the OpenAI API. Benchmark fixtures and recording inputs are synthetic. Review the entrant description, eligibility, public links and authenticated form limits before submission.

[Official event](https://ai-openbuild.devpost.com/) · [Rules and timeline](https://ai-openbuild.devpost.com/rules)
