# MindDebugger v0.2.1

This competition release hardens anonymous sessions and corrects the hard-elimination benchmark. The approved implementation is [d4c6a4a](https://github.com/xiao-wwww/minddebugger/commit/d4c6a4a7829505804bc94945399844e067a40c75). Feature development is frozen.

## Changes for visitors

- Pages offers Live AI and the browser-local demo immediately. It retries health checks while Render wakes. An active native session retains its token after HTTP 429.
- The service checks input and capacity before paid work. Visitor and shared-network limits operate inside the existing global PostgreSQL budget. SQLite writes use short transactions and revision checks.
- Generated experiments must evaluate under each applicable model. A failed proposal leaves the other experiments available. All eight misconception repairs use their registered Python rule and the verified witness output.

## Evaluation and evidence

Hard elimination recovered 3,821 of 5,000 in-family synthetic cases, up from 1,505 after allowing a fresh confirmation question. Incorrect decisions rose from 134 to 195 as abstentions fell from 3,361 to 984. All 22,000 records for the other four policies matched v0.2.0. The challenge policy missed its promotion gate. Adaptive diagnosis assigned a misconception to 96 of 1,000 simulated correct-rule learners. Human learning outcomes remain unmeasured. [Version comparison and cohorts](https://github.com/xiao-wwww/minddebugger/blob/v0.2.1/docs/V0.2.0-V0.2.1.md)

The archived v0.2.0 recording contains three real OpenAI calls, including a repair. v0.2.1 uses up to two calls for interpretation and composition and builds the repair deterministically. Release-candidate testing used mock and offline flows. In a separate, zero-call timing check, the candidate Pages build reached ready against public Render in 15.93 seconds. The instance's preceding sleep state is unverified. [Archived v0.2.0 recording](https://xiao-wwww.github.io/minddebugger/walkthrough.webm) · [Timing record](https://github.com/xiao-wwww/minddebugger/blob/v0.2.1/docs/evidence/v0.2.1/render-wake.json)

The candidate passed deterministic, PostgreSQL 16, Docker isolation and Chromium checks. The previous release remains available for rollback. [Deterministic CI](https://github.com/xiao-wwww/minddebugger/actions/runs/47994287124) · [Container, ledger and browser CI](https://github.com/xiao-wwww/minddebugger/actions/runs/47994287149) · [v0.2.0 release](https://github.com/xiao-wwww/minddebugger/releases/tag/v0.2.0)

[Open MindDebugger](https://xiao-wwww.github.io/minddebugger/) · [Live AI service](https://minddebugger-live.onrender.com)
