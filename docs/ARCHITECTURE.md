# Architecture

The React/TypeScript workspace calls one FastAPI service. SQLite stores expiring sessions and an independent provider-usage ledger. All session operations operate on a persisted JSON state. A scoped random bearer capability authorizes one session. Objective outputs, model identifiers and priors are server-owned.

1. A visitor selects a concept or provides an English statement. In free mode the OpenAI adapter maps it to an eligible scope. Guided and demo entry start directly with the corresponding registry and a uniform prior.
2. Each DSL v1 instance has exactly three fields: version, family and bounded integer seed. A family expands to a fixed sequence of typed operations. The compiler checks emitted syntax against the final AST allowlist. Changing a seed has no effect on family membership.
3. Admission compares a restricted CPython run against the baseline evaluator. It also computes private predictions for every active model. The generated-instance ID hashes the canonical DSL. Family ID prevents isomorphic repeated evidence within the attempt.
4. A finite response alphabet contains distinct predicted outputs plus an outside-answer category. Abstention is separate. Expected information gain and posterior update use symmetric noise of 0.10. Entropy uses bits. The selector breaks gain ties by source length and then content ID.
5. The controller requires two distinct informative answers, posterior of at least 0.90, a margin of at least 0.30, and binomial mismatch-tail compatibility of at least 0.025 for a unique decision. All-model poor fit may yield UNKNOWN after three informative observations. Eight questions is the upper limit including skips. In the fixed pool a persistent equivalence gives equal evidence and cannot meet the margin requirement.
6. A compact separating witness preferably comes from an observed mismatch. Object IDs are allocated from actual list identities and kept stable within execution. The repair includes a verified fact, learner restatement and three fresh exercises. Objective grading compares complete normalized output. Fresh diagnosis archives the first report and resets the prior.
7. The public simulation uses the same Python session, registry and inference modules through Pyodide in a dedicated browser worker. The release build runs the restricted native interpreter before publishing its finite corpus. The public simulation replays those traces and computes the next question and posterior for each visitor's answers. GitHub Pages serves static assets. The native API and OpenAI credentials stay off Pages.

## Main contracts

| Contract | Implementation and version boundary |
|---|---|
| Mental model | Stable registry ID, rule description, repair facts, scope and operation-specific deterministic semantics in program.py |
| Experiment | Canonical DSL, content hash, validated rendered source, family, per-model predictions and actual trace |
| Execution trace | After each source line, bindings, stable object edges and contents, accumulated stdout |
| Observation and belief | Attempt, question ID and answer, prior/posterior snapshots, gain and model mismatch counts |
| Session and report | Scope, phase, current question, revision, generated origins, ordered evidence, repair and transfer attempts |
| AI operation | Schema-validated response, prompt version, model identifier, timing, token usage and bounded failure code |

## Entry points

The public API exposes POST/GET/DELETE /api/session, POST /api/action and GET /api/health. Request bodies are strictly bounded and reject extra fields. X-Session is the capability for session reads and changes. Every action supplies the current revision. The learner sees the current question and aggregate uncertainty during diagnosis. After the diagnostic decision the report exposes the prediction matrix, posterior history, fit and witness. The standalone CLI is available through `python -m backend.engine`.

## Related work

Python Tutor provides step-by-step execution visualization. SMoL Tutor and the associated work on misinterpreters study executable accounts of learners' language-behavior misconceptions. MindDebugger combines a scoped hypothesis library, real traces, constrained OpenAI operations, active choice of experiments and transfer checks in one workspace. [Python Tutor](https://pythontutor.com/) · [SMoL paper](https://doi.org/10.1145/3649823)
## Competition branch additions

The v2 experimental-program representation encodes list shape, binding, ordered operations and observed names. Its compiler emits the same bounded statements as the fixed DSL. The worker returns the actual output and object trace. Admission compares equality partitions across the eligible rules, so renaming outputs alone cannot add a question. The session controller can select an admitted program using its existing expected-information-gain policy. The legacy deterministic bank and Bayesian stopping rule remain available. The independent challenge selector lives in the benchmark package. Its calibration gate failed. [Study and production decision](BENCHMARK.md)

On Render Free, native sessions live in ephemeral SQLite. Visitor reservations use an independent free PostgreSQL database. A row lock serializes checks for total currency, lifetime calls and tokens, session calls, the rolling rate and shutdown before any provider request. Docker Compose can use the persistent SQLite ledger instead. The keyless setup and provider-enabled deploy are separate steps. A missing ledger prevents any outbound AI call. The Pages entry probes only the configured HTTPS health endpoint and starts its local runtime independently. [Deployment controls](PUBLIC-LIVE.md)
