# MindDebugger — Master Specification

**Subtitle:** An AI-Powered Human Mental Model Debugger  
**Tagline:** Debug your thinking, not just your code.  
**Version:** 1.0 — approved product direction and development handoff  
**Event:** AI OpenBuild 2026 (Devpost)  
**Entrant:** Individual student entrant  
**Language:** English only  
**License:** MIT (for original project code; third-party licenses remain applicable)

> **Instruction to the implementation agent:** Start with GitHub repository creation, not application implementation. This document is the project owner's approved development baseline. Carry out the work, test it, commit it, push it, and provide verifiable deliverables. Do not reopen product selection, substitute a generic chatbot, or silently weaken acceptance criteria. The owner has delegated routine engineering decisions, not changes to the core product concept.

## 0. Execution mandate and first action

### 0.1 Repository bootstrap — M0, mandatory first milestone

Before writing application code:

1. Inspect the available GitHub authentication and identify the authorized account/namespace. Use the existing authenticated account rather than guessing an identity or creating a new account. Prefer the official GitHub connector or authenticated GitHub CLI where available.
2. Check whether the repository name `minddebugger` is available in that namespace. Create a **new public repository** named `minddebugger` (display name MindDebugger), with MIT licensing and the description `An AI-powered human mental model debugger for Python.` Do not overwrite, repurpose, delete, or modify an unrelated repository. If the name is unavailable, use a clearly distinct name such as `minddebugger-ai-openbuild` and record the decision.
3. Clone or initialize the repository in the working environment, set `main` as the default branch, and configure the correct remote. Establish `.gitignore`, `.env.example` (placeholders only), README, LICENSE, and a documentation directory. Copy this master specification into `docs/MINDDEBUGGER_MASTER_SPEC.md`. Record the actual work started during the event and relevant pre-existing dependencies.
4. Create and push a bootstrap commit. Verify the repository URL, remote branch, and commit SHA. Add a concise implementation plan, ADR index, and milestone checklist. Do not commit an actual `.env`, API key, credential, private record, or unrelated local file.
5. If repository creation or authentication is blocked, report the exact blocker and the minimum action required from the owner; preserve a local initialized project if possible. Do not claim a repository or push exists without verification. Do not bypass authorization. Proceed with independently feasible work when appropriate, then retry after authorization is resolved.

Suggested repository organization (the implementation agent may refine it):

```text
minddebugger/
  README.md
  LICENSE
  .gitignore
  .env.example
  compose.yaml
  frontend/
  backend/
    app/
      api/
      session/
      llm/
      registry/
      experiments/
      semantics/
      execution/
      diagnosis/
      repair/
      reports/
    tests/
  benchmarks/
    configs/
    learners/
    fixtures/
    results/
  docs/
    MINDDEBUGGER_MASTER_SPEC.md
    REQUIREMENTS.md
    ARCHITECTURE.md
    MENTAL_MODELS.md
    BENCHMARK.md
    LIMITATIONS.md
    SECURITY.md
    AI_USAGE.md
    adr/
  .github/workflows/
```

Use logical commits per milestone. Keep `main` runnable, or use short-lived development branches/PRs if required by the environment. Establish CI for core deterministic tests and frontend/backend builds. Never manufacture commit history, test results, deployment URLs, or screenshots.

### 0.2 Authority and change control

- **MUST** means a core requirement. **SHOULD** means a recommended engineering target or presentation improvement. **MAY** means optional.
- The owner has approved ADR-001 through ADR-021, including the OpenAI-only initial integration and English-only product. The consolidated ADR register in §17 is the decision record.
- Internal module names, directory organization, DSL syntax, precise API routes, data schemas, library versions, styling details, hosting provider, and non-core implementation details are delegated to the implementation agent. Record material decisions in the repository.
- Numerical targets are engineering goals, not measured results. Do not present them as results. Report deviations honestly.
- When time or resources are constrained, reduce the breadth of supported knowledge modules before cutting the core diagnostic/repair loop, genuine OpenAI integration, security, deterministic correctness, benchmark integrity, or accessible demo. Mark unsupported features explicitly. Do not claim completion of removed models or modules.
- If a critical approved requirement cannot be implemented, state the trade-off and actual scope. Do not silently replace it with a mock. A clearly labeled deterministic fallback is acceptable under the defined fallback rules, but is not proof of live AI integration.
- Keep the owner informed with verifiable repository links, commits, implemented features, test outputs, remaining risks, and blockers. Avoid unnecessary questions about delegated routine implementation details.

## 1. Competition context and delivery constraints

Official sources, checked 2026-12-08:

- Event and submission requirements: <https://ai-openbuild.devpost.com/>
- Official rules: <https://ai-openbuild.devpost.com/rules>

The event is an online, open-topic student AI hackathon. AI must contribute meaningfully to an actual working prototype or clearly identified interactive proof of concept. Existing libraries, APIs, models, and data can be used lawfully; disclose dependencies, AI assistance, and the distinction between earlier work and event-period contributions. The owner intends to enter solo; confirm eligibility against the official rules rather than asserting it on the owner's behalf.

**Submission deadline:** December 10, 2026, 11:45 PM EST (UTC−05:00), equivalent to December 11, 2026, 12:45 PM China Standard Time (UTC+08:00), or 04:45 UTC. Recheck the live event timeline before submission. Judging is scheduled for December 11–15, with results on December 17 (Eastern Time dates). Set an internal delivery cutoff well before the actual deadline; December 11, 10:00 AM China Standard Time is a suggested buffer, not an official deadline.

| Official judging dimension | Weight | Project response |
|---|---:|---|
| AI integration and technical execution | 30% | Real semantic understanding, constrained generation, deterministic execution, Bayesian active diagnosis |
| Originality and problem framing | 25% | A debugging workflow for mental models; explicit competing hypotheses and discriminating experiments |
| Usefulness and UX | 25% | Low-friction interactive workspace, accurate execution visualization, targeted repair |
| Testing and communication | 20% | Reproducible comparison, failure cases, limitations, actual screenshots and video |

Tie-breaks prioritize AI integration/technical execution and then originality. The owner's primary goal is competitive placement (first place or runner-up), so prioritize a reliable, memorable demonstration and technically defensible results over feature count.

The final package must include a working product, representative AI inputs/outputs, screenshots, a concise video or visual walkthrough, explanation of users/problem/features, methodology, stack, providers, dependencies/datasets, AI assistance disclosure, limitations and testing, and the entrant's role. Public repository and demo are strongly encouraged and required by our own delivery plan. The official site is authoritative if requirements change. Logged-in Devpost form constraints have not been independently verified; the owner or authorized agent must check them before actual submission. Do not invent a video-length rule or upload requirement.

## 2. Product definition

### 2.1 Problem

Learners can often repeat definitions without being able to predict program behavior. A conversational explanation may correct the visible answer without identifying the underlying rule that produced it. Standard programming exercises may expose a wrong answer but not distinguish multiple plausible misconceptions. MindDebugger makes these competing explanations explicit and testable.

### 2.2 Positioning (approved)

MindDebugger is a **human mental model debugger**. It borrows the structure of a software debugger and applies it to observable evidence about a learner's understanding. Python is the initial application domain; an ordinary AI programming tutor is not the product's primary identity. The user is a novice or intermediate Python learner seeking to understand object binding, mutation, references, function arguments, or scope.

| Software debugging | MindDebugger |
|---|---|
| Bug | Hypothesized misconception |
| Program state | Candidate mental models and belief distribution |
| Test case | Discriminating prediction experiment |
| Execution trace | Actual program states plus recorded learner predictions |
| Minimal reproduction | Smallest validated example exposing the mismatch |
| Patch | A targeted correction to the inferred rule |
| Regression test | Unseen transfer exercise |
| Debug report | Evidence, uncertainty, repair, and verification results |

Core elevator pitch:

> MindDebugger tests competing explanations of how you think Python works, finds a likely misconception through adaptive experiments, and verifies a targeted repair using real program execution.

### 2.3 Scientific and product claims

- The system infers candidate rules from answers; it does not read the user's mind, diagnose psychological conditions, or measure clinical cognition.
- Candidate probabilities are model-conditioned engineering beliefs, not clinically or psychometrically calibrated probabilities of the learner's mental state.
- A successful transfer test is evidence of correct performance in this session. It is not proof of durable learning or mastery.
- The novelty claim is the implemented combination of active diagnosis, deterministic semantic comparison, real execution tracing, and repair/transfer testing in one interactive workflow. Do not claim invention of tutoring, misconception diagnosis, Bayesian testing, or symbolic execution.
- Relevant prior work includes Python Tutor and SMoL Tutor/misinterpreters. Review and cite their actual sources in the repository before making detailed comparisons. Do not copy their code, assets, tests, or research claims without license review and attribution. This project does not require replicating those systems.

### 2.4 Core differentiator

The system uses a language model to understand free-form explanations and generate structured candidate experiments. A deterministic engine evaluates candidate misconception models, computes expected information gain, selects an informative question, updates its beliefs, and obtains correct program behavior from a real Python runtime. It can decline to diagnose when evidence is insufficient or incompatible with its model library.

```mermaid
flowchart TD
  U[English description of a mental model] --> L[OpenAI: understand and propose]
  L --> R[Registry of executable hypotheses]
  L --> X[Generate structured experiment candidates]
  X --> V[Deterministic validation and real execution]
  R --> V
  V --> I[Prediction matrix and information gain]
  I --> Q[Ask a discriminating question]
  Q --> B[Bayesian belief update and absolute fit]
  B --> T{Stopping criteria}
  T -->|Need more evidence| I
  T -->|Supported misconception| P[Minimal reproduction and execution trace]
  T -->|Correct or unresolved| O[Evidence report]
  P --> C[AI-assisted targeted repair]
  C --> G[Unseen transfer tests]
  G --> O
```

## 3. Scope, priorities, and user journeys

### 3.1 P0 — complete vertical slice

| Requirement | Acceptance evidence |
|---|---|
| Natural-language understanding | OpenAI maps English descriptions to relevant supported concepts; off-topic and vague inputs handled |
| Mental model registry | Versioned executable correct and erroneous semantic hypotheses |
| Experiment generation | OpenAI generates structured experiment proposals, which pass deterministic checks before presentation |
| Adaptive diagnosis | Bayesian updates, entropy, expected information gain, stopping rules and abstention work |
| Trusted execution | Validated DSL compiled to safe Python and executed under enforced restrictions |
| Trace | Actual variable bindings and object relations can be inspected step by step |
| Repair | Evidence-linked minimal reproduction, explanation, corrected rule, restatement |
| Verification | New deterministic transfer exercises with three difficulty levels |
| Report | Traceable diagnosis outcome, evidence, confidence, limits, test results |
| Web workspace | Real interactive end-to-end English UI, not a screenshot or mock |
| Evaluation | Reproducible deterministic comparison and documented failure cases |
| Delivery | GitHub repo, runnable container, accessible public demo (or explicit deployment blocker), documentation |

Target all five modules and 15 erroneous models, but implement the **Assignment/Aliasing** vertical slice first. If scope must be reduced, retain the fully functioning slice and explicitly list omitted modules/models. A nominally complete model library with incorrect semantic evaluators is worse than a smaller validated library.

### 3.2 P1 — competition enhancements

Highest value: adaptive-vs-random comparison, posterior history chart, experiment information gain ranking, before/after mental rule comparison, and an authentic reproducible interactive demo. Additional features if time permits: report export (Markdown or JSON), request latency/token/cost statistics, polished execution animation, and additional validated knowledge modules. Benchmark comparison is a mandatory competition deliverable even though it is not essential to the learner-facing runtime.

### 3.3 P2 — explicitly out of scope

No user registration/account synchronization, teacher portal, generalized education platform, support for other languages or subjects, model fine-tuning, arbitrary user Python execution, external browsing tools in the learner workflow, general-purpose IDE, long-term psychological profiling, or elaborate multi-agent orchestration. No full multilingual localization. Avoid dependencies (vector DB, LangChain, Redis, message broker, microservices) without a demonstrated need.

### 3.4 Three entry points

1. **Free Diagnosis:** describe an understanding in English, e.g., `When two names refer to a list, reassigning one name also changes the other.` OpenAI interprets it and selects a concept scope; request clarification if needed.
2. **Guided Diagnosis:** choose a supported module and optionally describe an understanding. The registry supplies the initial candidate set.
3. **Interactive Demo:** an accessible preselected scenario that makes the product easy to try without constructing a misconception. Offer an explicit demo-learner mode (simulated answers) or let visitors answer themselves. Simulated actions must be labeled. Run the real selection, update, execution, and verification code, not prerecorded probabilities or hard-coded diagnosis results. If no key is required, disclose use of the validated fixed experiment library and any template explanations.

### 3.5 Language and naming

All product UI, prompts, supported natural-language interaction, reports, demo content, documentation, and submission materials are **English only**. No second-language interface or translation feature. Do not reject every non-ASCII character mechanically; unsupported/non-English input should receive an appropriate English message. The system does not promise multilingual diagnosis.

## 4. Mental model registry and executable semantics

### 4.1 Approved model set

The following are engineered hypotheses, not an empirically ranked catalog of common learner errors. Use stable IDs. H00 is the correct semantics baseline. The MVP models one principal semantic deviation at a time. All operations not affected by that deviation should follow the supported correct Python semantics.

| ID | Module | Hypothesized rule |
|---|---|---|
| H00 | Baseline | Correct semantics of the supported Python subset |
| AS01 | Assignment | Assigning an existing list to another variable deep-copies it |
| AS02 | Assignment | Assigning an existing list to another variable shallow-copies it |
| MU01 | Mutability | `list.append` returns the same modified list instead of `None` |
| MU02 | Mutability | `list.append` creates/returns an appended copy without mutating the original |
| MU03 | Mutability | List `+` mutates the left list in place instead of creating a new list |
| MU04 | Mutability | Integer `+=` mutates a shared integer object, so aliases see the new value |
| AL01 | Aliasing | Names sharing an object are permanently linked; rebinding one also rebinds linked names |
| AL02 | Aliasing | A list slice represents the original list object itself rather than a new outer list |
| AL03 | Aliasing | A list slice recursively copies nested list objects |
| FN01 | Function Arguments | Binding a list argument to a parameter deep-copies it |
| FN02 | Function Arguments | Rebinding a parameter also rebinds the corresponding caller variable |
| FN03 | Function Arguments | Binding a list argument to a parameter shallow-copies its outer list |
| SC01 | Scope | Assignment to an existing global name inside a function updates the global rather than creating a local |
| SC02 | Scope | A function cannot read a global name without declaring it `global` |
| SC03 | Scope | Reading a name before its local assignment falls back to a global binding instead of raising `UnboundLocalError` |

The exact mutation/aliasing boundary in the table is a proposed executable interpretation of the previously approved natural-language rules. Document it and test it. In particular:

- AS01/AS02 apply to an explicit assignment from an existing list reference (not implicit copying on construction or all Python expressions); parameter binding is a separate operation. Specify the subset precisely in the registry.
- AL01 must have explicit link-creation, rebind, scope and unlink semantics. For the MVP, use simple same-scope name-to-name assignments and propagate rebinding to the linked names. Limit relevant templates to this behavior.
- AL02 should initially use full slices `a[:]` where predicting aliasing to the whole original list is unambiguous; do not pretend arbitrary slices are accurately modeled by this hypothesis.
- MU04 requires an abstract mutable numeric cell for the incorrect model, not a mutation of real Python integers or reliance on CPython integer interning. Define the behavior only for supported alias assignment and `+=` operations.
- FN02 only applies when the argument is a simple caller name, with a well-defined binding; reject or avoid ambiguous forms.
- SC01 applies to a simple function assignment to a pre-existing global name, including a documented effect on subsequent reads. SC02's erroneous prediction for forbidden reads should be a stable, specified error category. SC03 applies to a pre-existing global when the same function also assigns that name. Use test cases with no global declaration, and explicit `global` only if supported and validated.
- These definitions are engineering decisions for a restricted experiment system, not claims about what every learner with the misconception believes.

### 4.2 Registry contract

Each model must have:

| Field | Meaning |
|---|---|
| `id`, `version`, `concept` | Stable identifier, semantics version, module |
| `title`, `misconception` | English human-readable rule |
| `semantic_rule` | Precisely specified deviation from baseline |
| `applicable_operations` | DSL operations for which it applies |
| `predict(experiment)` | Deterministic canonical output/error, or explicit unsupported result |
| `distinguishing_experiments` | Reference fixtures with independently checked expectations |
| `repair_principle` | Correct rule and verified teaching facts |
| `limitations` | Boundaries, known equivalences, ambiguous cases |

The LLM cannot modify registry semantics at runtime. It may propose a natural-language hypothesis outside the registry; store it as unverified qualitative evidence only. It must not create arbitrary executable semantics, insert a new model into the Bayesian posterior, or assign an unsupported numeric confidence.

### 4.3 Correct semantics and model distinguishability

Use real CPython execution as the reference for H00. An internal baseline evaluator may be implemented for comparison, tracing consistency, and erroneous model evaluation, but it must agree with the real interpreter over every admitted benchmark/fixture experiment. Any mismatch is a validation failure, not a reason to overwrite the real result.

Produce a model distinguishability matrix. Given a fixed experiment pool and pair of hypotheses, mark whether any validated experiment has different canonical predictions for the pair. Retain witness experiment IDs. Check each model against H00 and all pairs that can occur in the same candidate set. If two are equivalent under the available experiments, report an equivalence set instead of inventing a unique result. Expand the pool when possible, within the defined scope and budget.

Example tests for AS01/AS02/H00:

| Experiment | H00 | AS01 | AS02 |
|---|---|---|---|
| `a=[1]; b=a; b.append(2); print(a)` | `[1, 2]` | `[1]` | `[1]` |
| `a=[[1]]; b=a; b[0].append(2); print(a)` | `[[1, 2]]` | `[[1]]` | `[[1, 2]]` |

Example test for AL01:

```python
a = [1, 2]
b = a
b = [3, 4]
print(a)
```

Expected H00: `[1, 2]`. Expected AL01: `[3, 4]`. AS01/AS02 also predict `[1, 2]` here, so combine with mutation experiments to distinguish them.

### 4.4 Multiple and unknown misconceptions

Do not enumerate all 2^15 possible combinations in the MVP. A candidate is H00 or a baseline with one principal deviation. Independent sessions across concepts are allowed. If observations cannot be explained adequately, broaden to the approved eligible registry or output UNKNOWN/AMBIGUOUS/INSUFFICIENT_EVIDENCE. Do not infer a specific compound rule without implementing and validating that rule. An unknown learner can be observationally equivalent to a known model; unknown detection is not universally possible.

## 5. Experiment DSL, generation, validation, and execution

### 5.1 Unified restricted experiment representation (ADR-013)

The LLM emits structured experiment proposals in a versioned, closed DSL, never arbitrary executable Python. The exact JSON syntax is delegated. Use typed discriminated unions and strict validation (reject unknown fields, malformed values and unsupported operation types). An experiment contains an ordered program, a defined prediction target (e.g., complete stdout or a normalized error), module tags, and non-authoritative explanatory metadata.

Required subset for the full scope:

- Literal integers, strings, lists and nested lists, with bounded size/depth.
- Name lookup, simple name assignment/rebinding, indexed reads and controlled indexed writes, supported slices, and `append`.
- Restricted arithmetic including list `+` and integer `+=`; explicit operator and operand type rules.
- Simple non-recursive function definition/call, argument binding, return, lexical local/global name resolution, and controlled observation with `print`.
- Error outcomes for relevant scope examples. Errors are valid observations if deliberately modeled; runtime failures such as timeout or invalid experiment construction are not learner predictions.

Do not implement imports, dynamic attributes, introspection, classes, comprehensions, arbitrary built-ins, eval/exec, file/network access, recursion, loops, concurrent execution, dunder access, reflection, or third-party libraries in generated programs. Do not allow arbitrary Python in a string field to become executable code. Ensure names are safe and cannot shadow trusted runtime helpers. Compile only validated nodes using a controlled renderer or Python AST construction. Validate the final emitted AST against the same narrow allowlist.

Example conceptual DSL (illustrative, not an immutable schema):

```json
{
  "schema_version": 1,
  "concept": "aliasing",
  "statements": [
    {"op": "assign", "name": "a", "value": {"kind": "list", "items": [1, 2]}},
    {"op": "assign", "name": "b", "value": {"kind": "name", "name": "a"}},
    {"op": "append", "target": {"kind": "name", "name": "b"}, "value": 3},
    {"op": "print", "value": {"kind": "name", "name": "a"}}
  ],
  "prediction_target": "stdout_or_error"
}
```

The implementation agent may choose a better representation that supports nested expressions, return values and statements while maintaining these guarantees. Keep DSL semantics documented, testable, and independent of model provider.

### 5.2 Generation and template library

- Seed the registry with curated, versioned, independently tested templates. Full-scope target: 30–50 base templates, plus validated variations. Variations changing only numbers are not necessarily new diagnostic evidence.
- OpenAI uses a structured response schema to generate candidate DSL programs or fill restricted template slots. The prompt includes supported operations, relevant semantic-rule descriptions, and the goal of obtaining discriminating outcomes; it does not authorize execution.
- Generate a bounded batch, validate candidates, deduplicate, and rank only admitted experiments. Reuse validated experiments and precompute prediction matrices as appropriate.
- Record provenance (`curated`, `llm_generated`, `llm_template_instantiated`), template family, validation status, actual generation model identifier, and schema/registry version. Do not call a curated fallback experiment AI-generated.
- Curated pool must permit a working demo without network access or API credentials, but live OpenAI generation must be exercised separately for the competition.

### 5.3 Validation pipeline

| Stage | Required checks |
|---|---|
| Structure | Valid strict schema, identifier and literal limits, supported operations, bounded program size/depth, semantic preconditions |
| Compilation | Deterministic DSL-to-Python rendering, final AST allowlist, no injected arbitrary code |
| Real execution | Isolated runtime, canonical stdout/error, termination within limits; correct reference result available |
| Semantic evaluation | Predictions computed by each applicable model, well-defined result or explicit unsupported; reject candidates not evaluable for the active model set |
| Diagnostic utility | At least two active hypotheses differ, positive information gain beyond tolerance, no repeated/isomorphic evidence as appropriate |
| Presentation | One unambiguous answer target; answer choices and prompt consistent with real output and model predictions |

An admitted diagnostic experiment MUST have predictions for the entire active quantitative candidate set, unless the candidate set is explicitly redefined and the evidence replayed under documented rules. Do not silently treat a missing prediction as a wrong answer. Retain separate counters for raw proposals, invalid proposals, executable proposals and diagnostically useful proposals. The aspiration of >=95% validation success concerns the raw generated candidate denominator; report actual results and separate structural/execution validity from positive information gain. Do not remove rejected candidates from the denominator.

### 5.4 Execution isolation

Use a real Python interpreter for correct outputs and runtime traces. Do not use `eval` or `exec` on text supplied directly by users or the model. A separate child process or hardened isolated worker may run the code generated exclusively by the validated DSL compiler. Restrict inherited environment, network, filesystem access, process creation, privileges, wall-clock/CPU/memory, output length and concurrency. The worker must not inherit `OPENAI_API_KEY` or other service credentials. Use a non-root process, minimal filesystem access and no network where feasible. Enforce a short timeout and terminate timed-out workers. Docker alone is not sufficient isolation; a production deployment must enforce real controls and fail closed on unavailable security mechanisms. Treat all proposal fields and user input as untrusted data.

Implementation can choose platform-appropriate limits; suggested initial configurable ceilings are 30 DSL statements, nesting depth 4, bounded collection lengths, small literal sizes, short process timeouts, and capped stdout/trace size. These are delegated starting values, not immutable requirements. Test denial of import/file/network/reflection, malicious names/strings, oversize requests, invalid operations, attempts to smuggle source code into fields, and resource-limit failures. Do not expose a general-purpose execution endpoint.

### 5.5 Execution tracing

Trace actual supported execution states with a trusted instrumentation layer, not LLM-invented diagrams. Snapshot after each supported statement or event (including call entry/exit, mutation, reassignment, and output). Record frames/scopes, variable-to-object reference edges, list contents with nested references, relevant return values, stdout/errors, and source line. Assign stable per-execution abstract object IDs based on observed identities; never portray raw process addresses or rely on integer interning as educational evidence. Preserve identity across mutations and differentiate a new outer list from shared nested elements. Label visualized values vs reference identities clearly. The UI can offer previous/next and playback controls. Ensure trace outputs agree with actual execution; fail or flag unsupported traces rather than inventing states.

## 6. Adaptive diagnosis algorithm

### 6.1 Candidate selection and prior

OpenAI interprets the user's English description and returns relevant registered concept/model IDs, a concise restatement, and any unverified alternative. Validate IDs against the registry. A deterministic policy builds the quantitative candidate set from supported models in the matched concept scope, including H00. Do not allow the LLM to arbitrarily remove plausible in-scope hypotheses or supply numerical priors. For MVP use uniform priors over the chosen scope; document the scope and prior. Guided mode establishes the selected concept directly. If fit is inadequate and cross-module evidence suggests a broader scope, expand deterministically within the implemented registry and replay recorded informative answers under the expanded prior; record the change. If replay cannot be done on comparable predictions, report uncertainty instead of inventing a posterior.

### 6.2 Canonical observations and response model

Use deterministic normalization of Python values, stdout and supported exception categories. Preserve type distinctions (`True` vs `1`, `None` vs the string `"None"`), list ordering and line order. A structured answer UI (e.g., randomized multiple choice from distinct canonical outcomes plus `I don't know`, optionally an explanation) is recommended for reliable grading. Correct output and each distinct active model outcome must be representable. Include an `Other` mechanism if useful; map explicitly outside-prediction answers to a defined category. Do not leak hypothesis names, prediction matrix, correctness, or choice-order clues while diagnosing. Do not rely on a language model to determine whether an objective answer matches a canonical result. Optional reasoning text informs explanation or clarification, not an uncalibrated likelihood.

For a question E, let the finite response alphabet A(E) include its unique possible answer choices and, if used, an explicit other category. `I don't know`/skip is separate and does not update evidence. For each candidate model i, compute the deterministic prediction y_i(E). A simple symmetric response noise model for K >= 2 choices is:

```text
P(a | H_i, E) = 1 - epsilon              if a == y_i(E)
              = epsilon / (K - 1)       otherwise
```

Use a small positive configured epsilon (e.g., 0.10 as a calibration starting point); keep likelihoods normalized, nonzero and consistent between selection and update. K=1 experiments have no diagnostic discrimination and are excluded. Alternative noise models are allowed if documented, normalized, calibrated without using the final test set, and used consistently. The noise parameter used by the diagnosis engine is distinct from the simulated learner's noise level. Report both. Treat skipped questions as no Bayesian evidence; they still count against the interaction budget.

### 6.3 Bayesian update

For informative observation a on experiment E:

```text
weight_i = P(a | H_i, E) * prior_i
posterior_i = weight_i / sum_j(weight_j)
```

Update in log-space or with stable normalization. Validate finite numbers and probability sum within tolerance. Track the exact observation sequence, answer alphabet, likelihood parameters, model set and version, before/after distributions. If invalid likelihood or zero mass is encountered, produce a controlled error or uncertain result, not a fabricated uniform reset.

### 6.4 Expected information gain

Use Shannon entropy in bits:

```text
H(p) = -sum_i p_i * log2(p_i), with 0*log2(0) := 0
P(a | E) = sum_i p_i * P(a | H_i, E)
IG(E) = H(p) - sum_a P(a | E) * H(posterior after a)
```

For each eligible, not-yet-asked experiment, compute IG using the same likelihood model as the update. Choose the largest expected information gain. Use deterministic tie-breaking (e.g., lower complexity, stable experiment ID) and log the reason. Clamp tiny negative floating-point artifacts only within a documented tolerance. Do not rank using observed answer correctness, future responses, or hidden simulated learner identity. Do not reuse a question or isomorphic template variant as independent evidence without a justified design.

Sanity fixture with four equally probable models and noiseless hypothetical answers: a 2:2 partition produces 1 bit, a 1:3 partition approximately 0.811 bits, and a 4:0 partition zero. This fixture is a test of information gain, not a claim about observed users. With nonzero response noise the expected gains are lower; compare against independent mathematical fixtures.

### 6.5 Absolute fit and abstention

A high relative posterior can arise even when every hypothesis poorly predicts the answers. Track model fit independently of normalized posterior, using prediction agreement and a documented likelihood-based or mismatch-based compatibility test under the response model. A possible initial implementation is a binomial-tail mismatch test for non-skipped observations with homogeneous epsilon; use an appropriate extension or calibrated score when assumptions differ. Fit must account for sample count and changing scopes; avoid an overconfident UNKNOWN decision based on a single unexpected answer. Calibrate thresholds using independent development scenarios, including unknown, mixed and noisy learners, and freeze them before held-out testing.

If fit is poor across **all** viable quantitative hypotheses, widen the candidate set where supported or abstain. Report a concise explanation of the evidence that could not be accounted for. A match with a known model cannot exclude observationally equivalent unknown models. Avoid interpreting any percentage as a validated psychological measure.

### 6.6 Stopping rules (ADR-011)

A unique supported diagnosis requires all of the following initial criteria:

- Highest posterior >= 0.90.
- Difference between top and second candidate >= 0.30 (30 percentage points).
- At least two informative, non-redundant experiments, with distinct evidence.
- Absolute fit passes the calibrated check.
- Active hypothesis is distinguishable from remaining alternatives with the available evidence; no unresolved equivalence class is being hidden.

Thresholds are starting engineering parameters; document any calibration changes and freeze before final benchmark. A two-question minimum does not by itself guarantee a valid diagnosis. Count all diagnostic interactions including skipped questions toward the maximum of **8** per diagnostic attempt. Continue while a useful validated experiment remains, evidence is insufficient, and budget allows. If no experiment can distinguish the remaining candidates, report ambiguity; if the budget is exhausted without support, report insufficient evidence. Never use an impossible stopping condition to loop indefinitely.

| Result | Meaning and next step |
|---|---|
| `CONFIRMED` | Evidence supports a registered erroneous rule within the model assumptions; initiate repair |
| `CORRECT` | Evidence supports H00 in the tested scope; produce scoped result, do not invent a misconception |
| `AMBIGUOUS` | Multiple viable candidate models cannot be sufficiently distinguished |
| `UNKNOWN` | Available model family does not adequately explain observations |
| `INSUFFICIENT_EVIDENCE` | Not enough informative evidence (budget, skips, interruption, or limited experiments) |

`CONFIRMED` is an internal state identifier; use qualified English UI language such as `Evidence supports this hypothesis` and disclose uncertainty. A high posterior alone is never enough.

## 7. Session lifecycle and evidence management

Deterministic session state machine; the LLM cannot transition it directly.

| State | Purpose |
|---|---|
| `INITIALIZING` | Create session and metadata |
| `UNDERSTANDING` | Interpret description or request clarification |
| `HYPOTHESIZING` | Validate and establish candidate set |
| `DIAGNOSING` | Select one experiment, accept observation, update beliefs |
| `DIAGNOSED` | Supported registered rule or correct result |
| `INCONCLUSIVE` | Insufficient or ambiguous evidence |
| `UNKNOWN` | Out-of-model evidence |
| `REPAIRING` | Present reproduction, trace, and targeted correction |
| `VERIFYING` | Run fresh transfer tests |
| `COMPLETED` | Final report with actual outcome |

```mermaid
stateDiagram-v2
  [*] --> INITIALIZING
  INITIALIZING --> UNDERSTANDING
  UNDERSTANDING --> HYPOTHESIZING
  HYPOTHESIZING --> DIAGNOSING
  DIAGNOSING --> DIAGNOSING: informative question remains
  DIAGNOSING --> DIAGNOSED: criteria met
  DIAGNOSING --> INCONCLUSIVE: ambiguity or insufficient evidence
  DIAGNOSING --> UNKNOWN: model fit failure
  DIAGNOSED --> REPAIRING: supported misconception
  DIAGNOSED --> COMPLETED: correct in tested scope
  INCONCLUSIVE --> COMPLETED
  UNKNOWN --> COMPLETED
  REPAIRING --> VERIFYING
  VERIFYING --> COMPLETED: passed or session stopped
  VERIFYING --> REPAIRING: retry correction
  VERIFYING --> HYPOTHESIZING: new diagnostic attempt
  COMPLETED --> [*]
```

Separate the **diagnosis** and **repair/teaching** phases. During diagnosis do not disclose the correct answer, individual model rules/predictions, or the hidden matrix. Showing them can change the learner's mental model mid-measurement. Once teaching occurs, a new diagnostic attempt must not reuse the previous posterior as though the learner had remained unchanged. Preserve previous evidence as a separate phase and initiate a documented fresh belief state. Limit retries/attempts with a configurable small session cap; support ending voluntarily and returning an honest incomplete report. Enforce current-question IDs and idempotent submission/optimistic concurrency so duplicate browser requests cannot double-update beliefs. Validate that client input cannot override phase, correct answer, score or posterior.

Record an immutable-in-session diagnostic event trace including event ID, timestamp/order, prior and new state, trigger, experiment and observation IDs, active registry versions, belief snapshots, information gain, fit statistics, stopping reason, and provenance. Retain sufficient data to replay every deterministic decision. Store only what is needed and allow deletion.

## 8. Repair and transfer testing

### 8.1 Minimal Reproduction

Choose a small validated experiment that separates the supported misconception from H00 and demonstrates the observed mismatch. Prefer an actual experiment in which the user gave the erroneous prediction; if using a newly generated witness, label that distinction. A deterministic complexity measure (number of statements/operations/values) can rank witnesses. Display the actual user's prediction where available, hypothesized erroneous model prediction, and actual interpreter result. Do not claim globally minimal code unless minimality was proven; label it `minimal reproduction` in the practical debugger sense of a compact witness.

### 8.2 Trace and divergence

Provide step-by-step actual object/variable/scope visualization. Explain where the predicted behavior diverges from the correct binding/mutation rule; use model evaluator predictions and actual trace facts. Do not attribute an unspoken chain of reasoning to the user. Example:

```python
a = [1, 2]
b = a
b = [3, 4]
print(a)
```

After `b = a`, both names refer to one list. After rebinding `b`, `a` still refers to the first list, and `b` refers to a new list. The interpreter prints `[1, 2]`. Distinguish actual Python behavior from a hypothetical erroneous linked-name rule.

### 8.3 Patch

OpenAI generates a short targeted explanation using verified facts: supported hypothesis, user's observed predictions, actual trace and outputs, and correct repair principle. The deterministic system anchors code and outputs to stored experiment data. Present a before/after rule comparison and invite the learner to restate the corrected rule. Do not treat a persuasive explanation or LLM assessment of prose as a verified pass. A vetted static explanation is permitted in labeled fallback mode.

### 8.4 Regression tests

Generate new, validated exercises from held-out template families or independently verified variations. Do not simply ask the exact prior question again. Three difficulty levels:

| Level | Test goal |
|---|---|
| L1 | Basic application with changed values or a new simple instance |
| L2 | Transfer to a different code structure or operation order |
| L3 | Combination with related supported concepts, e.g., parameter binding + mutation + rebinding |

Example L3:

```python
def update(x):
    x.append(3)
    x = [4, 5]

a = [1, 2]
update(a)
print(a)
```

The real output is `[1, 2, 3]`. Show the actual result only after the answer is submitted. Grade canonical predicted outputs deterministically; request a short explanation as qualitative feedback. Define pass criteria (recommended: all required fresh levels answered correctly in the final verification attempt); log attempts and failures. On failure, offer another repair or a new diagnostic attempt with fresh beliefs. Never rewrite failures as passes. Scope the report's claim to the tests actually passed and label incomplete cases honestly.

### 8.5 Mind Debug Report

Report includes session ID, date, supported concept, registry/schema/model versions, result status, candidate model(s), posterior and absolute fit with limitations, evidence experiment IDs and user predictions, question-selection reasons, belief history, observed divergence, compact reproduction, actual trace reference, repaired rule, transfer attempts and results, and fallback/AI provenance. Example fields: `Bug ID`, `Misconception`, `Evidence`, `Diagnosis Confidence (model-conditioned)`, `Minimal Reproduction`, `Likely Rule Mismatch`, `Patch`, `Regression Tests`, `Status`. Use `Verified in Session` only after the required transfer tests pass; no durable mastery claim. Unresolved sessions receive evidence reports without a fabricated repair diagnosis.

## 9. LLM integration — OpenAI (final approved revision)

### 9.1 Provider and configuration

Use the **OpenAI API** for development, live testing and the intended live online demo. Use the official Python SDK and Responses API with schema-constrained structured outputs where supported by the chosen model. Build a small provider-neutral adapter contract, but implement and exercise only OpenAI in the MVP. Do not add a second vendor or local LLM deployment.

Configure the model through `OPENAI_MODEL`, key through `OPENAI_API_KEY`, and optional authorized project/organization settings through environment configuration. Select an available supported model after checking the account, structured-output compatibility, quality, latency and cost. Do not invent a specific model's availability, hard-code an unavailable model name, or embed a key. The owner intends to use any available OpenAI API benefit; actual eligibility, balance, activation and key availability are **unverified prerequisites**, not guaranteed credits. If no valid key or balance is available, report it and retain the offline workflow while requesting only the necessary configuration through a safe channel. Never ask for a key in public issue, commit, frontend, video, or logs. Do not claim live integration was tested when only mock/fallback tests ran.

### 9.2 Three bounded operations

| Interface | Inputs | Structured outputs and validation |
|---|---|---|
| `Understand` | English learner description, allowed concepts and model IDs, supported scope | Relevant registered concept/IDs, neutral restatement, optional clarification request, optional unverified hypothesis; validated enums and bounded strings |
| `Generate` | Current concept and registered semantic definitions, supported DSL/schema, generation objective, prior experiment families (only necessary context) | Bounded candidate DSL proposals with provenance; strict deterministic validation and evaluation |
| `Explain` | Verified model rule, observed predictions, actual outputs, trace facts, repair principle | Concise explanation, targeted before/after rule, restatement prompt; no authority to change recorded facts or score |

Retain explicit prompt versioning in the repository. Put instructions in privileged prompt content; treat learner descriptions, answers and generated content as untrusted data. Do not grant the model tools to execute code, manipulate files, browse, call arbitrary endpoints, change session state or alter probability data. Validate all returned IDs/DSL; handle refusal, invalid structured data, timeout and rate limits. Ground explanations in actual data, render code/output separately from LLM text, and provide vetted correct repair facts. If generated explanatory prose conflicts with verified facts or is unusable, fall back to a curated explanation rather than displaying a contradiction. Free-form explanation accuracy cannot be guaranteed solely by JSON validation; include representative manual review/grounding tests and document this limitation.

### 9.3 Failure handling and cost

Use timeouts, bounded retries/backoff, response/candidate limits, and a configurable session/request budget. Record sanitized model name, usage, latency, errors, fallback provenance and estimated cost using actual usage and verified pricing if available. Do not log secret-bearing headers or full sensitive prompts. Keep deterministic benchmarking offline; separate live LLM evaluations and cap spending/request counts. Protect public demo with request throttling, input size limits, session quotas, server-side global cost/rate limits, and graceful budget-exhausted fallback. No unbounded LLM loops. Use the owner-authorized API credentials only for this project.

The fallback uses validated curated experiments, deterministic diagnosis, and vetted template explanations. Free-input fallback may request guided concept selection rather than pretending to understand text with AI. Label provider availability and mode visibly; never disguise fallback as live AI. Test both modes end to end.

## 10. System architecture and engineering contracts

### 10.1 Modular monolith (ADR-008)

Use a frontend and one cohesive backend service with explicit internal module boundaries. The restricted execution worker may be a separate process/container for isolation. No distributed microservice framework is required.

```mermaid
flowchart TD
  UI[React TypeScript workspace] <--> API[FastAPI session API]
  API <--> S[Deterministic session controller]
  S <--> O[OpenAI adapter]
  S <--> D[Diagnosis engine]
  S <--> R[Repair and verification engine]
  S <--> DB[(SQLite session store)]
  O --> G[Structured experiment generator]
  G --> V[Experiment validator]
  MR[Versioned mental model registry] --> SE[Semantic evaluator]
  V --> SE
  V --> EX[Isolated Python execution]
  EX --> TR[Trusted execution tracer]
  SE --> D
  EX --> D
  TR --> R
  D --> R
  DB --> REP[Report generator]
```

| Component | Responsibility | Trust boundary |
|---|---|---|
| Session Controller | Phase transitions, question/attempt budget, observation acceptance | Deterministic; sole writer of authoritative state |
| LLM Service | Understand, Generate, Explain | Untrusted proposals; no execution or state authority |
| Mental Model Registry | Stable validated rules and correct repair principles | Versioned, developer-controlled |
| Experiment Generator | Curated candidates and schema-constrained AI proposals | No candidate used until validated |
| Experiment Validator | Safety, execution, semantic and diagnostic checks | Deterministic gate |
| Semantic Evaluator | Predict output/error under each supported hypothesis | Deterministic, independently tested |
| Python Execution Engine | Actual correct interpreter output | Restricted process; no service secrets |
| Execution Tracer | Capture correct state transitions and identities | Trusted runtime instrumentation |
| Diagnosis Engine | Priors, likelihood, Bayes, entropy, IG, fit, stopping | Deterministic; auditable |
| Repair Engine | Reproduction selection, grounded explanation, fresh transfer questions | Objective grading independent of LLM |
| Session Store | Persist scoped session evidence and versions | Access-controlled, deletable |
| Report Generator | Render evidence, status, limits, benchmark provenance | Stored facts, not generated numerical claims |

### 10.2 Suggested technology stack (approved)

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript, preferably a lightweight Vite setup |
| Styling | Tailwind CSS |
| Code display | Monaco Editor in read-only mode, or a comparable lightweight read-only code component if bundle constraints demand it |
| Object graph | React Flow |
| Charts | Recharts |
| Backend | Python + FastAPI |
| Data contracts | Pydantic |
| Persistence | SQLite |
| Math | Python standard library; NumPy only where useful |
| LLM | Official OpenAI Python SDK, Responses API, configurable adapter |
| Test | Pytest; suitable frontend unit/integration/E2E tooling |
| Deployment | Docker / Docker Compose; public HTTPS demo |
| Version control / CI | GitHub, GitHub Actions or equivalent available CI |

Pin compatible dependency versions, lock frontend dependencies and document the tested Python/Node versions. Choose current supported package versions from actual documentation during implementation. If a suggested UI library proves impractical, an equivalent component is allowed provided the approved interaction and verification behavior remain intact. No arbitrary framework migration that delays the vertical slice.

### 10.3 Core data contracts

Define shared, typed schemas and version them. The following names and semantics are required; exact field encoding is delegated.

| Entity | Required information |
|---|---|
| `MentalModel` | ID, version, concept, formal deviation, operations, prediction function reference, distinguishing witnesses, repair facts, limitations |
| `Experiment` | ID/content hash, DSL/schema version, rendered code, normalized correct outcome, private predictions, answer choices, template family, origin, validation result, complexity |
| `Observation` | ID, session/attempt/question IDs, selected canonical outcome or skip, optional reasoning, sequence, accepted timestamp |
| `BeliefState` | Candidate IDs/versions, initial prior, posterior, entropy, fit values, likelihood parameters, evidence count, scope history |
| `ExecutionTrace` | Experiment/version, execution steps, source location, frames, name/object edges, contents, observed stdout/error, limits |
| `DebugSession` | Session ID, phase, attempt number, budget, concept, evidence history, active question, diagnosis outcome, repair/verification records, fallback mode, versions |
| `DiagnosticEvent` | Event ID, previous/new state, trigger, evidence IDs, before/after belief snapshots, decision explanation |
| `VerificationResult` | Level, unseen experiment, prediction, expected output, correctness, attempt, provenance |

Use the same canonical answer type throughout DSL evaluation, runtime, prediction matrix, answer normalization, Bayesian likelihood and grading. Explicitly distinguish valid predicted exceptions from worker failures, schema failures, missing data and unknown outcomes. Assign stable content hashes to deduplicate exact experiments; separate structural template-family IDs for semantic redundancy detection. Validate serialization/round trips. Never trust client-provided correct answers, posterior values, model identities, or verification scores.

### 10.4 Suggested API surface

The implementation agent can choose REST routes and data formats, but must provide equivalent capabilities:

- Start a session (free, guided, or demo), accept validated clarification, retrieve the current public workspace state.
- Obtain a currently selected question and submit a response or skip with question ID and attempt ID. Return the next allowed phase or question. Prevent stale/double submissions.
- Retrieve reproduction and actual trace only after diagnostic disclosure is permitted; start and submit fresh verification questions.
- Fetch a final/partial report; clear/delete one's session; get a minimal readiness/health status. Provide a safe benchmark summary endpoint or static verified report if displayed in the UI.
- Public response DTOs must exclude hidden diagnostic correct answers, private prediction matrices, specific model identities/rules and per-model probabilities before disclosure. Do not just hide these in CSS; they must not be present in normal learner-mode payloads. Likewise hide transfer answers before submission. An explicitly labeled demonstration mode may disclose additional teaching detail only when it does not pretend to be an unbiased learner diagnosis.
- Use server-side session ownership via a secure, unguessable session identifier and/or scoped cookie; enforce access controls for report and deletion endpoints. No shared endpoint returning all learners' records. Protect cookie-based state-changing endpoints against CSRF where applicable; restrictive CORS. Validate input length, content and types; escape/render text safely. Provide useful errors without leaking traces, secrets or other sessions.

## 11. Web UX and visual design (ADR-006, ADR-016–018)

### 11.1 Workspace layout

A desktop-first dark, IDE-inspired single-page workspace. It must look and behave like an actual diagnostic tool. Use semantic labels, keyboard-accessible controls, adequate contrast, visible focus states, and text/icon indicators in addition to status colors. Keep transitions responsive and make errors actionable. A responsive narrow-screen stacked layout is acceptable; do not sacrifice desktop flow.

```text
+------------------------------------------------------------------+
| MindDebugger        Python                 Mode / Session         |
+------------------------------------------------------------------+
| Input > Hypothesize > Diagnose > Debug > Repair & Test > Report   |
+-----------------+-----------------------------+------------------+
| MENTAL MODEL    | EXPERIMENT WORKSPACE        | DIAGNOSTICS      |
|                 |                             |                  |
| Session context | Syntax-highlighted code     | Uncertainty      |
| Evidence log    | Prediction prompt/options   | Information gain |
| Model history   | Explanation / trace viewer  | Object graph     |
| (phase gated)   | Primary actions             | Execution trace  |
+-----------------+-----------------------------+------------------+
| Session status | Question budget | Live AI / labeled fallback     |
+------------------------------------------------------------------+
```

| Phase | Left panel | Central workspace | Right panel |
|---|---|---|---|
| Input | Supported concept modules | English explanation or guided/demo entry | Scope and concise usage guidance |
| Hypothesize | Candidate count, not candidate identity | Clarification if needed | Initial uncertainty |
| Diagnose | Answered experiment history without answer reveal | Code, prediction target, answer choices, skip, optional reasoning | Current entropy, remaining budget, expected IG without revealing predictions |
| Debug | Full permitted model evidence and posterior history | Compact witness, learner/model vs actual outcome | Actual object graph and step controls |
| Repair | Before/after rule | Grounded explanation and restatement | Trace and evidence anchors |
| Verify | Test level and progress | New experiment and prediction | Per-test feedback after submission |
| Report | Hypotheses and evidence references | Full Mind Debug Report | Belief/entropy curves, metrics, limits |

### 11.2 Diagnostic disclosure rules

During actual diagnosis do not display names or descriptions of hidden candidate rules, specific model predictions, correct output, object state revealing the answer, or individual posterior bars. Show aggregate uncertainty, question count, candidate count, and a non-leading selection explanation (e.g., `Selected to distinguish competing explanations`). After diagnosis disclose the prediction matrix, posterior histories, actual outputs, fit and selection rationale. This preserves both assessment integrity and interpretability. In unresolved cases, reveal limitations and appropriate evidence without claiming a diagnosis. Transfer tests follow the same rule for their hidden answers.

### 11.3 Core UI acceptance scenarios

- Visitor can enter a supported misconception in English and progress from input through diagnosis, actual execution replay, repair, fresh tests, and report.
- Visitor can select a guided module without a long setup. Unsupported modules are visibly unavailable rather than silently mapped to another module.
- Demo visitor can complete a representative AL01 or AS01/AS02 scenario quickly; all output and posterior states are computed by real backend logic. If the visitor changes an answer, diagnosis changes appropriately. Simulated learner behavior is labeled.
- Correct-knowledge learner receives a correct-in-scope result rather than a forced correction. Ambiguous, skipped, contradictory, unknown, exhausted and failure paths have meaningful UI states.
- Live vs fallback is visible. API failures do not freeze UI. Loading states prevent duplicate submissions; useful retry/skip guidance. No hard-coded benchmark graphs, posterior changes, trace outputs, or user success badges.
- User can inspect a report and its evidence and delete the session. Include a concise scope/limitations section and a link to actual benchmark documentation.

### 11.4 Visual treatment

Use a restrained dark palette, syntax highlighting, readable typography and a consistent grid. Use neutral colors for candidate model bars and uncertainty; red/green for genuine mismatch/pass statuses with accompanying text. The object graph should show name nodes, object nodes, edges, mutation and rebinding distinctly, with stable identities across steps. Show posterior charts only where allowed. Avoid decorative AI mascots, generic chat bubbles dominating the workspace, misleading animations, and irrelevant dashboards. Actual interactivity is higher priority than pixel-level polish.

## 12. Benchmark and scientific evaluation (ADR-010)

### 12.1 Research questions

1. Within the specified model family, can the method recover the underlying simulated rule?
2. Does expected information gain reduce the number of questions relative to fair random and fixed policies under comparable coverage and accuracy?
3. How does noise change accuracy, coverage, question count and erroneous confident diagnosis?
4. Can the independent fit check reduce wrong confident diagnoses for out-of-family learners?
5. What meaningful capabilities are provided by OpenAI beyond a fixed experiment library (natural-language mapping, validated proposal diversity, repair personalization)?

### 12.2 Simulated learner design

Build independent simulated learner policies and independent expected-output fixtures. **Do not call the diagnosis engine's own model prediction function as the learner oracle in the main benchmark.** The evaluator and learner may share the documented semantic specification and experiment input format but must not share the same implementation of the prediction decision. Use manually specified prediction tables/fixtures or an independently implemented simulator, with independently derived outputs. Include held-out programs/template structures not used to tune registry/selection thresholds. A same-function self-consistency test may exist as a separate unit test, clearly labeled and excluded from the main claim.

| Type | Ground truth / behavior |
|---|---|
| Ideal | Independently specified output under one registered erroneous rule, no noise |
| Correct | Actual correct behavior in scope, tested against H00 |
| Noisy | Specified error distribution around the hidden rule |
| Guessing | Partial random guesses with documented distribution |
| Mixed | Independent compatible combination of two or more deviations; not assumed identifiable by MVP |
| Unknown | Independent rule outside the registered set, including observationally equivalent and distinguishable cases |

Use balanced or explicitly weighted scenario sampling. Define known ground truth for every in-family scenario. Label mixed/unknown scenarios and their distinguishability conditions; do not pretend all can be identified. For noise tests use learner-side noise levels 0%, 5%, 10%, 20%, 30%. Clearly distinguish deliberate random response that can by chance equal the true prediction from forced wrong-answer noise; define the selected convention and use it consistently. Use paired seeds per learner/trial and a deterministic per-experiment response draw where suitable so methods that ask the same question receive equivalent noise. Never let a policy inspect the hidden learner identity or future response table.

### 12.3 Primary baseline comparisons

| Group | Question selection | Inference | Purpose |
|---|---|---|---|
| A — Random | Seeded uniform random among eligible unseen questions | Same Bayesian engine, fit, stopping rules | Isolate question selection effect |
| B — Fixed | Predefined frozen order, same eligible pool | Same Bayesian engine, fit, stopping rules | Compare non-adaptive sequence |
| C — LLM-only | OpenAI chooses questions and proposes final model using observed answers | LLM classification, no Bayesian selector | Secondary end-to-end comparison, not causal isolation of IG |
| Full | Expected IG maximization | Bayesian update + fit/abstention | Proposed method |

For A/B/Full share candidate scope, priors, eligibility, pool, answer interface, interaction budget, noise scenarios, and stop criteria; only question selection differs. Random/fixed may be restricted to the same common usable pool, but should not accidentally use an IG ranking or leak future information. Predefine fixed order independent of held-out outcomes. Track max budget = 8 and include unsuccessful sessions. Use the same initial curated/validated pool for deterministic comparisons to isolate IG; if comparing generative augmentation, treat that as a separate experiment with a frozen generated pool and clear provenance. No live LLM calls in the large deterministic benchmark.

For C, use a smaller fixed, stratified test subset with a documented token/request budget and the same available experiment descriptions, observed answers and output label set, while withholding hidden learner identities. Restrict questions to validated experiment IDs or a documented common pool; use structured outputs and record invalid choices/failures, actual model and prompts. Do not claim C's results isolate IG since multiple components differ. If credentials or budget prevent completion, report `not run` and why; do not fabricate data. Do not compare accuracy across unequal cohorts as if they were matched.

### 12.4 Metrics — pre-register exact denominators

Let N_known be all in-family scenarios, N_decided_known be known cases with a unique supported decision, N_correct_known be known cases with the correct model decision, and N_wrong_known be decided known cases with a wrong model. H00 is a legitimate model decision. Abstentions are not silently removed from headline performance.

| Metric | Definition |
|---|---|
| End-to-end known-model accuracy | N_correct_known / N_known (abstention counts as not solved) |
| Conditional accuracy | N_correct_known / N_decided_known; report with coverage; undefined if zero decisions |
| Diagnostic coverage | N_decided_known / N_known |
| Wrong unique diagnosis rate | N_wrong_known / N_known; also report wrong/decided where relevant |
| False diagnosis on out-of-family learners | Fraction of distinguishable mixed/unknown cases assigned a misleading unique registered model; label observational equivalence separately |
| Unknown detection | UNKNOWN count / designated out-of-family scenarios; also report broader abstention including ambiguous and insufficient evidence |
| Mean/median questions | All completed attempts including abstentions and skips, up to budget; also stratify by outcome |
| Entropy reduction | Initial minus terminal entropy, plus per-question curve; note scope changes if included |
| Relative question reduction | (mean_random - mean_full) / mean_random, paired cohort with accuracy/coverage side by side |
| Generation validity | Admitted structural/execution/semantic-valid proposals / all raw proposals; report diagnostic-utility rate separately |
| Live LLM behavior | Mapping accuracy on independently labeled descriptions, proposal validity/novelty and representative grounded repair checks, latency, tokens/cost, failures |

Provide counts, denominators, and uncertainty measures (e.g., paired bootstrap confidence intervals for main comparisons if feasible), not just percentages. Avoid claiming significance without an appropriate analysis. Report whether performance varies by model, noise and scope. Include unsuccessful runs, invalid responses, skip behavior and reason-coded abstention. Synthetic results are algorithmic performance under stated assumptions, not educational efficacy. Never use simulated users to support a claim about measured improvement in real learners.

### 12.5 Ablation study

| Variant | Controlled change | Expected question, not assumed result |
|---|---|---|
| Full | All mechanisms | Reference |
| w/o IG | Random selection, same other components | Does adaptivity reduce questions? |
| w/o Bayes | Hard exclusion or documented elimination policy | Is soft updating robust to errors? |
| w/o Fit Check | Remove independent fit gate, keep relative stopping | Does fit reduce confident wrong diagnoses on unknown/mixed? |
| w/o LLM Generation | Fixed validated pool only | Does generation add useful, diverse, appropriate experiments? |

For LLM ablation, keep held-out prompts and deterministic evaluation constant where possible. Evaluate the meaningful extra value of AI (understanding English descriptions and proposing valid discriminating experiments, personalization grounded in trace facts). Do not invent an improvement in raw diagnosis accuracy if the curated pool already suffices. Document any generation failures and comparison limitations. A curated fallback is a robustness feature, not evidence that live AI contributed to the observed deterministic benchmark.

### 12.6 Target scale and targets

| Item | Engineering target (not a guaranteed result) |
|---|---:|
| Registered erroneous models | 15 (plus H00), subject to validated scope reduction |
| Concept modules | 5 |
| Base experiment templates | 30–50 |
| Raw generated candidate validation success | >=95%, separately report useful-candidate rate |
| Diagnostic budget | <=8 questions per attempt |
| Deterministic benchmark | >=5,000 scenario trials, evaluated on paired deterministic policies |
| Ideal-model end-to-end accuracy | >=95% |
| Ideal diagnostic coverage | >=95% |
| Mean questions vs random | target >=25% relative reduction with comparable accuracy/coverage |
| Transfer levels | 3 |

The later approved 5,000-trial benchmark supersedes the earlier preliminary 500-session scale. At least 5,000 deterministic learner scenario trials across the defined test matrix is the final target; evaluating three policies on the same scenario set yields at least 15,000 policy-session runs if all complete. If a more practical distribution is chosen, disclose scenario and policy-run counts separately. Do not impose this scale on expensive live LLM baselines. A target miss is a result, not permission to select favorable trials or tune on the final held-out test set. Diagnose root causes and record the limitation.

### 12.7 Reproducibility and deliverable files

- Freeze registry/DSL/experiment-pool versions, selection policy, seeds, thresholds, noise parameters and baseline prompt/config before the final held-out runs. Keep calibration and held-out configurations separate. Record changes and rerun rather than overwriting unfavorable results.
- Store raw per-scenario/per-policy records (CSV or JSONL) with scenario ID, seed, true rule/type, noise, policy, observations, result, predicted model, reason, question count, correctness and version; omit private personal data. Include aggregate tables and scripts producing figures from raw data.
- Provide a simple documented one-command deterministic benchmark from a clean checkout without an API key. Provide a separate opt-in budget-limited live LLM evaluation command.
- Produce at least noise-vs-accuracy and noise-vs-question-count plots, plus coverage/error table, actual ablation results and distinguishability matrix. Include independent fixtures, test-set construction, environment metadata, limitations and failure examples in `docs/BENCHMARK.md`.
- Make raw synthetic benchmark results and scripts publicly available in the repository, subject to licensing/security checks. Include representative live AI examples with secrets/private input removed. Do not claim a benchmark ran until the command succeeds and the outputs are inspected.

## 13. Verification and test plan

Use automated tests wherever possible, independently expected results for semantic behavior, and actual browser E2E runs. CI must run deterministic tests without an API key. Keep live API tests explicitly opt-in. Verify actual runtime integration separately; mocks only test contracts and error handling.

| Test family | Minimum acceptance cases |
|---|---|
| DSL schema/compiler | Valid canonical programs, invalid IDs/types/ops, escaping, bounds, unsupported structures, final AST agreement |
| Baseline semantics | Real CPython oracle vs internal H00/trace over all admitted fixtures; canonical values/errors |
| Each implemented wrong model | At least one witness differing from H00, independent expected outcomes for affected and unaffected operations, boundary cases |
| Pairwise distinguishability | Witness per distinguishable pair, documented equivalence sets |
| Bayesian math | Normalization, uniform/nonuniform priors, noise, repeated answer handling, skips, edge probabilities, independent numeric fixtures |
| Information gain | Known noiseless 2:2 / 1:3 / 4:0 fixtures, noisy likelihood consistency, deterministic tie-break, no repeated question, no hidden information |
| Fit / stopping | High posterior poor fit case, two-question minimum, margin, unknown/ambiguity, max budget, correct model, empty pool |
| Session | Valid/invalid transitions, duplicate/stale responses, budget, early stop, fresh prior after teaching, delete |
| Execution security | Source injection, forbidden AST/operations, env/secret exposure, file/network attempts, oversized/time-limited requests, fail-closed worker |
| Trace | Alias vs new object, nested shallow/deep effects, mutation/rebinding, supported function scopes, actual stdout agreement |
| LLM | Structured valid/invalid results, unsupported IDs, prompt injection attempts, timeout/rate limit, safe fallback, genuine live integration with user-authorized key |
| Repair | Reproduction linked to evidence, no invented outputs, correct explanation facts, new transfer templates, deterministic grading, failed/incomplete vs verified states |
| API/public UI | Hidden outcomes absent from diagnosis payload, scoped session access, input validation, real browser flow, error/fallback, responsive/keyboard usability |
| Reproducibility | Clean clone, documented container startup, deterministic test/benchmark runs, raw-to-chart reconstruction |

Required independent fixtures (expand these):

- `a=[1]; b=a; b.append(2); print(a)` -> H00 `[1, 2]`, AS01/AS02 `[1]`.
- `a=[[1]]; b=a; b[0].append(2); print(a)` -> H00/AS02 `[[1, 2]]`, AS01 `[[1]]`.
- `a=[1,2]; b=a; b=[3,4]; print(a)` -> H00 `[1, 2]`, AL01 `[3, 4]`.
- `a=[1]; x=a.append(2); print(x)` -> H00 `None`, MU01 `[1, 2]`.
- `a=[1]; a.append(2); print(a)` -> H00 `[1, 2]`, MU02 `[1]`.
- `a=[1]; b=a; c=a+[2]; print(b)` -> H00 `[1]`, MU03 `[1, 2]`.
- `a=1; b=a; b+=2; print(a)` -> H00 `1`, MU04 `3` under documented abstract wrong semantics.
- `a=[1]; b=a[:]; b.append(2); print(a)` -> H00 `[1]`, AL02 `[1, 2]`.
- `a=[[1]]; b=a[:]; b[0].append(2); print(a)` -> H00 `[[1, 2]]`, AL03 `[[1]]`.
- Function argument mutation/rebinding/nested list fixtures distinguish FN01/FN02/FN03; scope fixtures include reading an existing global, assigning a same-name local, and reading a local before assignment. Manually derive all expected wrong semantics and check real H00 outputs/errors. Do not require a wrong model to predict outside its declared behavior without specifying it.

The listed fixtures are expected results to verify during implementation, not completed test results. Add negative/adversarial and held-out fixtures. Write tests before or alongside registry implementation. Check security in an owned/authorized environment only.

## 14. Development milestones and exit gates

Implement in vertical slices. Prioritize end-to-end functionality, true AI integration and real evidence before extending feature breadth. Dates below are a target schedule for the owner and Work, not a promise of asynchronous execution or completion.

| Milestone | Goal | Exit gate / evidence |
|---|---|---|
| M0 — Repository bootstrap | Create public GitHub repository first | Repo URL, `main`, actual bootstrap commit SHA, spec and plan committed, MIT, no secrets |
| M1 — Deterministic core | Assignment/Aliasing slice, H00 + executable erroneous rules, DSL, validator, actual Python worker/trace, posterior/IG/fit | Independent fixtures, distinguishability, numeric tests, safe execution, CLI or API diagnosis passes |
| M2 — Full user vertical slice | Session states, English IDE workspace, input to report, reproduction and fresh tests | Real browser E2E for supported misconception, correct case, unresolved case; actual computed trace and outcome |
| M3 — OpenAI integration | Understand/Generate/Explain with structured outputs, safe validation, bounded use, labeled fallback | Successful actual authorized API requests and inspected results; invalid-response/failure tests; no key leakage |
| M4 — Extend validated scope | Add remaining modules/model hypotheses in priority order | Each model independently tested, H00 witnesses, updated matrix, no broken E2E; unsupported modules clearly listed |
| M5 — Evaluation | Paired deterministic benchmark, ablations, limited live LLM evaluation, raw outputs and plots | Reproducible command, >=5,000 deterministic scenario target, factual documented results, known limitations |
| M6 — Release and submission package | UI polish, public deployment, Docker, documentation, demo recording assets, Devpost draft | Clean checkout build, real accessible demo/explicit blocker, CI results, release commit, verified links and truthful submission materials |

**Suggested time allocation:** Dec 8 — M0/M1 and begin M2; Dec 9 — M2/M3 and as much M4 as can be validated; Dec 10 — M5/M6 and reliability/polish; Dec 11 morning (China Standard Time) — final verification and submission before the official deadline. If M4 threatens M5/M6, freeze a smaller coherent model set. Implement the full user journey before spending time on report export, advanced animations or broader coverage. Document any deferred scope.

### 14.1 Milestone reporting

After each milestone report actual commit SHA and repository link, files/features changed, exact tests/commands run and pass/fail counts, observed results, limitations/blockers and next milestone. Push and verify completed changes. If a test failed, do not report the milestone as fully passed. Keep a requirements-to-test traceability matrix in the repo or README. Use issues/PRs where helpful, without needless workflow overhead. Do not ask the owner to decide ordinary library/configuration details unless they affect costs, permissions, security, or approved scope.

## 15. Security, privacy, deployment, and operational readiness (ADR-015, ADR-019)

### 15.1 Minimum security requirements

The threat model includes malformed/malicious learner input, prompt injection, arbitrary source injection through generated DSL, worker breakout or resource exhaustion, API key leakage, exposed answer keys, cross-session data access, HTML/script injection, and public API abuse. Apply least privilege and server-side enforcement. No user-supplied arbitrary execution, no network-enabled experiment worker, no secrets in frontend bundles, output, traces, screenshots, docs, logs, commits, or benchmark artifacts. Use sanitized error responses. Include a SECURITY.md with the actual controls and known residual risks. Never describe an untested sandbox as secure against all attacks. If public hosting cannot provide adequate execution restrictions, do not expose unsafe live execution; provide a clearly labeled safe curated demo and document the blocker while retaining local validated isolated execution.

### 15.2 Privacy

Do not request names, contact information, school identifiers, private source files or clinical data. Limit stored text to the session purpose. Disclose that live OpenAI mode sends necessary descriptions and experiment context to the provider, and that users should not enter private information. Support local/session deletion, avoid persistent analytics unless necessary, and define a short configurable retention policy for public demo records. Protect session identifiers and database access. Never publish real learner sessions without explicit permission; public benchmark data should be synthetic or otherwise authorized. Avoid logging full user text by default. Do not represent this prototype as an educational or psychological assessment with validated human performance.

### 15.3 Deployment and credentials

Final target: public GitHub source + reproducible Docker deployment + HTTPS public demo that judges can access without requesting permissions. Choose hosting based on available infrastructure, supported worker isolation and actual cost. The agent is not authorized to purchase a service, create an unrelated account, enter a payment method, expose an API key, or incur unbounded charges on the owner's behalf. Seek explicit owner action only if credentials, permissions or spending authorization are necessary. If deployment is blocked, provide the exact reason, tested local Docker instructions, video/visual demonstration, and a concrete safe deployment path; do not fabricate a public URL.

Provide `.env.example` with placeholders and documented settings for model, key, API timeouts, per-session/global budget, rate limits, worker limits, allowed origins, demo/fallback mode and retention. Use deployment secret management. Confirm actual authorized OpenAI calls; keep keys server-side. A Pro subscription or API credit eligibility is not assumed. A deterministic no-key demo must clearly show its offline mode. Ensure Docker builds and starts from a clean clone with a documented command such as `docker compose up --build` (adapt to actual repository). Run smoke tests on the deployed environment and verify the public link from a clean/unauthenticated browser, with no reliance on private workspace permissions. Include health/readiness checks and handle API/worker/database failures gracefully.

## 16. Final competition deliverables (ADR-020, ADR-021)

### 16.1 Repository and documentation

Deliver these documents (may be organized differently if all content remains discoverable):

| File | Required content |
|---|---|
| `README.md` | English pitch, real screenshot, live demo link if available, actual implemented scope, quick start, fallback vs live, test/benchmark commands, results summary and limitations |
| `docs/REQUIREMENTS.md` | P0/P1/out-of-scope, requirement IDs, acceptance mapping and status |
| `docs/ARCHITECTURE.md` | Actual architecture, module contracts, state/data flow, provider boundaries |
| `docs/MENTAL_MODELS.md` | Precise implemented semantic deviations, correct baseline, witnesses, distinguishability and scope |
| `docs/BENCHMARK.md` | Independent learner construction, frozen configs, metrics, actual raw/aggregate results, reproducibility, failures and limits |
| `docs/LIMITATIONS.md` | Model-family assumptions, observational equivalence, noisy answers, single-deviation limitation, scope, simulation vs human evidence, explanation risks |
| `docs/SECURITY.md` | Threat model, actual restrictions, operational limits, secret handling and residual risks |
| `docs/AI_USAGE.md` | Exact model/API usage, development assistance by AI including this specification/Work, AI-generated parts, dependencies and event-period human/project contributions |
| `docs/adr/` | Approved ADR register and implementation decisions/deviations |
| `benchmarks/` | Reproducible scripts, independent fixtures, frozen configs, seeds, raw synthetic data, plots |
| `LICENSE` / dependency notices | MIT for own code, required third-party notices/licenses |

Ensure all claims reflect the release commit. Keep actual version identifiers, deployment link, testing commands and evidence. Include real known failure/limitation examples, not generic filler. Respect third-party licenses; do not add code/assets without authorization. Document which work was created during the event and what libraries/models existed previously. The individual entrant owns product design decisions and must review the implementation/submission; disclose AI coding assistance accurately rather than suggesting all code was written manually.

### 16.2 Devpost project information draft

**Project name:** MindDebugger — Human Mental Model Debugger

**Elevator pitch:** Debug your thinking, not just your code. MindDebugger uses AI-generated experiments, executable Python semantics, and adaptive hypothesis testing to identify likely misconceptions and verify targeted repairs.

The final agent should draft an English project description with the following structure, tailored to the actual product:

- Inspiration/problem and intended users.
- What it does: from natural-language hypothesis to evidence-driven diagnosis, actual trace, repair and unseen verification.
- How we built it: OpenAI API, constrained DSL, real Python execution, independent semantic models, Bayesian updates and expected information gain, React/FastAPI architecture.
- Challenges: model assumptions, ambiguous/unknown hypotheses, validation/security, avoiding answer leakage, independent benchmark design.
- Accomplishments: actual completed features, actual benchmark metrics with denominators and scope, accessible links.
- What we learned and future work: broader models and independently designed human studies, only as future work.
- Limitations and failure case: an actual observed example, plus clear synthetic benchmark disclaimer.
- Stack, model/provider, datasets/fixtures, open-source components and AI assistance; individual entrant's actual role and contribution.

Use the actual field names and length restrictions found in the authenticated Devpost form. The wording above is a draft, not proof of official form requirements. Do not submit inaccurate or premature claims. Provide a review-ready package to the owner; final submission and any irreversible publication/account actions must respect the owner's authorization and actual access. The GitHub repository itself is explicitly authorized to be created as public for this project.

### 16.3 Demo narrative (recommended 2–3 minutes; not an official duration requirement)

| Time | Content |
|---|---|
| 0–15 s | Problem: a learner can give wrong predictions for different reasons; introduce debugging mental models |
| 15–35 s | Real English input and OpenAI concept interpretation; show the experiment workspace |
| 35–65 s | Answer two or more adaptive experiments; uncertainty changes; do not disclose answers prematurely |
| 65–95 s | Reveal the supported hypothesis and actual interpreter witness; step through alias/rebinding object graph |
| 95–120 s | Targeted correction and fresh verification test(s); show actual report |
| 120–150 s | Explain LLM proposal vs deterministic validation, Bayes/IG; show actual benchmark comparison and clear synthetic-data label |
| 150–165 s | State a real limitation, show repo/demo link, end with tagline |

Record real product operation. If accelerated/edited, do not fabricate results. Use a reproducible guided demonstration where helpful and visibly disclose a simulated learner or fallback mode. Aim to include a genuine OpenAI-powered interaction; do not use offline simulation as sole proof of AI integration. Include real screenshots of the workspace, trace, report and benchmark. If a video cannot be recorded automatically, prepare an exact shot list, tested demo steps and a visual walkthrough with actual screenshots; explain the blocker to the owner. Do not claim a recording or upload that does not exist.

### 16.4 Release checklist

- [ ] Public repository created and remote `main` verified; MIT and third-party attribution.
- [ ] Spec/ADR and all actual documentation committed; no secret or personal data exposure.
- [ ] Clean installation/build, deterministic tests, and browser end-to-end flow verified.
- [ ] OpenAI live integration actually exercised with authorized credentials; fallback visibly labeled and tested.
- [ ] Implemented model/experiment scope truthful; independent predictions, distinguishability, safety and hidden-answer tests pass.
- [ ] Benchmark executed; actual results, raw records, scripts, frozen configs, figures and limitations published.
- [ ] Working public demo tested without login/permission, or deployment blocker and runnable alternative documented.
- [ ] Real screenshots and short demo video or visual walkthrough prepared; links accessible.
- [ ] English submission draft includes problem, AI role, representative inputs/outputs, testing, actual failure case, team role, stack and AI assistance disclosure.
- [ ] Final owner review of eligibility, event deadline, current form and submission materials; do not assert submission unless receipt/confirmation is actually observed.

## 17. Approved ADR register (001–021)

The following register consolidates the owner's sequential decisions and final bulk approval. It is the normative product decision baseline; detailed requirements above specify the implementation. The final owner amendments supersede earlier suggestions about AI provider choice and bilingual input.

| ADR | Decision | Approved resolution |
|---|---|---|
| 001 | Product positioning and initial scope | MindDebugger, human mental model debugger; Python initial application domain; competition-first, solo |
| 002 | Mental model representation | Hybrid registry and LLM-proposed qualitative hypotheses; quantitative models require executable predictions; uncertainty allowed |
| 003 | Adaptive inference | Bayesian updates and maximum expected information gain; no pure LLM scoring |
| 004 | Experiment reliability | Constrained generation, real execution, deterministic wrong-semantics evaluation, five target concepts, diagnosis separate from teaching, no arbitrary code |
| 005 | Repair workflow | Compact reproduction -> actual state trace -> targeted repair -> fresh regression tests -> evidence report |
| 006 | UI | IDE-inspired three-panel workspace, stage-dependent disclosure, meaningful failure states |
| 007 | MVP prioritization | Complete vertical slice first; full scope targeted, reduce breadth if necessary; benchmark mandatory |
| 008 | Architecture | Modular monolith, neural/symbolic responsibility split, structured module contracts, approved React/FastAPI stack |
| 009 | Model library | H00 + 15 single-deviation models, restricted semantics, distinguishability matrix, unknown/mixed limitations |
| 010 | Evaluation | Independent simulated learners, fair deterministic baselines, bounded LLM baseline, noise and ablations, reproducible >=5,000 scenario target, report true results |
| 011 | State and termination | Deterministic state machine, relative posterior + absolute fit + evidence, max 8 questions, explicit unresolved outcomes |
| 012 | LLM provider (final amendment) | Use OpenAI API for development/testing/live demo; official SDK/Responses API, configurable adapter, no second provider in MVP |
| 013 | Experiment representation | Closed, typed DSL compiled deterministically into restricted Python; evaluate identical input under candidate semantics |
| 014 | Candidate prior | LLM concept mapping only; deterministic scope and uniform initial prior including H00; documented expansion/replay |
| 015 | Security and privacy | Least privilege, worker isolation, bounded DSL/resources, server-only keys, minimal data, deletion, no arbitrary code execution |
| 016 | Language (final amendment) | English only throughout; no bilingual interface or interaction feature |
| 017 | Entry modes | Free Diagnosis, Guided Diagnosis, Interactive Demo with genuine algorithm execution and honest provenance |
| 018 | Branding | MindDebugger; An AI-Powered Human Mental Model Debugger; Debug your thinking, not just your code. Dark professional IDE design |
| 019 | Delivery/deployment | Public demo + Docker + GitHub; live AI and labeled no-key fallback; cost and access limits |
| 020 | Open source/docs | Public repository, MIT for original code, full technical/evaluation/security/AI-disclosure documentation |
| 021 | Competition communication | Approximately 2–3 minute English walkthrough recommended, real product/evidence, actual limitations and Devpost materials |

## 18. Final instruction to the implementation agent

Begin now with **M0: create the new GitHub repository**, initialize it, commit this master specification and the milestone plan, and verify the remote. The product owner has approved the direction and core architecture. After M0, proceed to implementation and testing rather than conducting another broad ideation cycle. Use the real environment and actual evidence for every milestone. Maintain a small validated scope if necessary to finish in time.

Do not ask the owner to reconfirm ADRs that are already approved. Ask only for genuinely blocking permissions/credentials, material budget authorization, or a proposed change to core requirements. Report failures and trade-offs directly. The owner will use the delivered repository, demo, tests, benchmark and competition materials for final submission review.

**Definition of done:** A real, runnable English MindDebugger prototype demonstrates meaningful OpenAI use, executable Python hypothesis testing with active Bayesian diagnosis, honest uncertainty, deterministic execution and evidence-linked repair/verification; the repository, reproducible evaluation, actual documentation and competition demonstration are accessible and truthful. Feature claims are restricted to what the release actually implements and verifies.
