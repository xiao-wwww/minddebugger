# Approved architecture decisions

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

