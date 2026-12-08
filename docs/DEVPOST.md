# MindDebugger — Human Mental Model Debugger

## Elevator pitch

Two learners can predict the same wrong output for different reasons. MindDebugger asks Python questions that separate competing explanations, shows where a prediction diverged from execution and checks the corrected rule on fresh examples.

## Inspiration and intended users

A novice can memorize that variables “refer to objects” and still expect two names to remain linked after reassignment. A single wrong answer tells a teacher little about the rule the learner applied. We designed a debugger for those rules, with a hypothesis, a separating test, an execution witness and a regression check.

## What a visitor can try

Try typing “After b = a, I believe reassigning b changes a too” in Live AI Mode. Predict what each program prints. In the archived v0.2.0 anonymous session, OpenAI proposed three valid experiments. The debugger admitted two, selected one as the second question, identified the linked-name rule, and showed the rebinding trace. The scripted learner then passed three transfer exercises. Offline Demo Mode also lets you explore the debugger using the fixed library.

[Judge entry](https://xiao-wwww.github.io/minddebugger/) · [Live AI](https://minddebugger-live.onrender.com) · [Watch the v0.2.0 Live AI recording](https://xiao-wwww.github.io/minddebugger/walkthrough.webm) · [Public source](https://github.com/xiao-wwww/minddebugger)

## How it works

GPT-6.2 Sol interprets an English description and proposes a bounded sequence of Python operations. In v0.2.1, the repair uses the model-specific Python rule and the actual witness output. The service compiles each proposal through its allowlisted DSL, runs it in a restricted CPython worker, and admits a generated experiment when its outcomes separate registered rules in a new way. The next question maximizes expected information gain. Bayesian updates and a mismatch check can lead to a supported rule, correct-in-scope result or abstention. FastAPI, SQLite, React and TypeScript implement the native workspace. Pyodide runs the Python controller in the public curated simulation.

[Representative AI inputs and outputs](evidence/live.json) · [Architecture and related work](ARCHITECTURE.md) · [AI disclosure](AI_USAGE.md)

## What we tested and learned

Across 5,000 in-family synthetic scenarios the adaptive method identified the correct rule 4,484 times, averaging 2.57 questions. Random selection solved 4,175 on the same cohort and averaged 4.12. A separate 500 scenarios exercised guessing, skips, out-of-family and mixed behavior. These results describe an engineered simulation. A concrete failure occurred in all 100 mixed recursive-copy trials: the selected questions supported only one component before stopping. The corrected hard-elimination comparison recovered 3,821/5,000 after allowing a fresh confirmation question. The adaptive method assigned a misconception to 96/1,000 synthetic correct-rule learners and abstained on 81. Human learning outcomes remain unmeasured.

[Evaluation, raw data and uncertainty](BENCHMARK.md) · [Scope and limitations](LIMITATIONS.md)

The v0.2.0 generation study made 12 real OpenAI requests across three synthetic English scenarios. Nine composed proposals ran successfully; seven structures were distinct, and two new outcome partitions survived admission. On a separate 5,000-case paired cohort, adding those experiments recovered 4,593 rules versus 4,454 with the fixed bank. A counterevidence study also found a trade-off: an extra challenge reduced wrong declarations but pushed too many known learners into abstention. The stable inference rule remains active. Participants in a human study to date: zero. [Live interactions](../benchmarks/results/v0.2/composition-live.json) · [v0.2.0 offline walkthrough](evidence/v0.2/offline-walkthrough.webm) · [Human study protocol](USER-STUDY.md)

Live access is anonymous and budget-limited. The archived v0.2.0 recording shows a scripted learner and three successful OpenAI operations, including an AI repair. v0.2.1 uses at most two provider calls and generates the repair from verified evidence. Its acceptance used offline and mock scenarios plus a public health probe. [v0.2.1 release notes](RELEASE-v0.2.1.md) The entrant will review and submit the Devpost form. [Hosted operation receipts](evidence/v0.2/live-browser.json) · [Restart and budget evidence](evidence/v0.2/render-restart.json)

## Entrant and sources

Individual entrant: product direction, core architectural decisions and competition requirements. Codex assisted with specification and implementation, tests, benchmark tooling, documentation and release work. The project was built during the event using pre-existing languages, libraries and the OpenAI API. Benchmark fixtures and recording inputs are synthetic. Review the entrant description, eligibility, public links and authenticated form limits before submission.

[Official event](https://ai-openbuild.devpost.com/) · [Rules and timeline](https://ai-openbuild.devpost.com/rules)
