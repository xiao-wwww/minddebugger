# Implementation plan and acceptance gates

Each gate requires a commit, recorded commands and observed results. Verify remote main after pushing. Record failures and scope reductions alongside the corresponding requirement.

| Gate | Implementation | Acceptance evidence |
|---|---|---|
| M0 | Public repository and project baseline | Public access, main, identical specification, MIT license, remote SHA |
| M1 | Assignment and aliasing DSL, bounded worker, object trace, semantic hypotheses and adaptive inference | Independent output fixtures, pairwise witnesses, posterior and gain tests, CLI diagnosis |
| M2 | FastAPI and SQLite sessions, React workspace, repair and transfer | Browser runs for supported, correct and inconclusive outcomes, hidden-answer checks |
| M3 | OpenAI Responses API for interpretation, experiment generation and repair | Authorized live requests, reviewed outputs, validation and failure tests, usage records |
| M4 | Extend only independently validated hypothesis families | Per-model tests and distinguishability matrix, regression runs |
| M5 | Freeze benchmark configuration and run paired policies with independent learner fixtures | Raw records, denominators, ablations, plots and limitations |
| M6 | Package, deploy, verify public access and prepare submission | Clean build, CI, smoke tests, actual screenshots and owner review |

The first runnable slice targets assignment and aliasing. Freeze validated scope before evaluation. Keep live evaluation spending bounded by owner authorization. The specification records the submission deadline as December 11 at 12:45 China Standard Time. Recheck the event schedule before submission.
