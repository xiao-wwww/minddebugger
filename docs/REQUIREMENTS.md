# Release acceptance map

| ID | Requirement | Status and evidence |
|---|---|---|
| R01 | Public project, main, MIT, immutable project baseline | [M0](https://github.com/xiao-wwww/minddebugger/commit/33004e74b9d22da36f654e34a4f945bb524a440f) |
| R02 | Executable hypotheses, restricted interpreter, actual object identity and active diagnosis | [M1 core tests](../backend/tests/test_core.py), [kernel denial checks](../backend/tests/test_isolation.py) |
| R03 | Genuine English workspace, guarded observations, uncertainty, repair and transfer | [Browser scenarios](../tests/browser_flow.py), [session access and concurrency tests](../tests/test_api.py) |
| R04 | Real OpenAI understanding, proposals, grounded repair, failure and budget enforcement | [Live evidence](evidence/live.json), [contract tests](../tests/test_provider.py), [live browser workflow](../tests/browser_live.py) |
| R05 | Validated registry breadth | Partial against the 15-error target. Eight errors plus H00. [Implemented rules](MENTAL_MODELS.md), [within-scope matrix](evidence/witnesses.json) |
| R06 | Reproducible paired benchmark and live comparison | [5,500 scenarios and limitations](BENCHMARK.md), [raw records](../benchmarks/results/raw.jsonl.gz) |
| R07 | Docker service and anonymous HTTPS demonstration | [Container and Pages workflow](../.github/workflows/release.yml), [public demo smoke test](../tests/public_demo.py) |
| R08 | Competition materials, actual screenshots and walkthrough | [Draft for entrant review](DEVPOST.md), [evidence](evidence/) |
| R09 | Live backend publicly hosted | Passed anonymous Render Live AI diagnosis, composed generation, repair, transfer, deletion and health on restart. [Browser receipt](evidence/v0.2/live-browser.json) · [PostgreSQL ledger continuity](evidence/v0.2/render-restart.json) |
| R10 | Final entry and eligibility | Owner review pending. The authenticated Devpost submission fields and receipt are unverified. |

The approved sections and original milestones are in [the specification](MINDDEBUGGER_MASTER_SPEC.md) and [implementation plan](PLAN.md). This release freezes a validated subset to preserve the diagnostic loop and evaluation integrity.
