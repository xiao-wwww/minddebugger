# MindDebugger v0.2.1

**An AI-powered human mental model debugger for Python.** Predict a program’s output, inspect the rule that best fits your answers, and test a targeted correction on fresh programs.

[Open MindDebugger](https://xiao-wwww.github.io/minddebugger/) · [Live AI Mode](https://minddebugger-live.onrender.com) · [Watch the archived v0.2.0 Live AI session](docs/evidence/v0.2/live-walkthrough.webm)

![Archived v0.2.0 repair workspace showing the linked-name prediction, actual Python output, posterior and object trace](docs/evidence/v0.2/repair-1440.png)

On the Pages entry, choose **Enter Live AI Mode** to describe your rule in English. The hosted debugger proposes experiments, shows what changed in Python’s object graph, and checks your correction on three fresh programs. **Start session** runs the browser-local demo, including while the live service is waking or its budget is exhausted. In v0.2.1, OpenAI interprets the learner’s description and proposes experiments. The repair uses the diagnosed model’s Python rule and the observed output. The v0.2.0 video includes a third provider call for the repair. [Release notes](docs/RELEASE-v0.2.1.md) · [Version comparison](docs/V0.2.0-V0.2.1.md) · [Public acceptance evidence](docs/PUBLIC-LIVE.md) · [English learner study kit](docs/USER-STUDY.md)

## Try a session

Start the interactive demo. Choose **Use simulated prediction** to follow a learner who expects names to stay linked after rebinding, or make your own predictions. Once the evidence supports a rule, compare the recorded prediction with CPython output and step through the object trace. Restate the corrected rule, take three transfer tests and inspect the report. Correct-in-scope, unknown and insufficient-evidence outcomes have their own paths.

The public GitHub Pages simulation runs the real Python session controller in a browser worker with a finite library of native CPython traces captured at build time. Your public-demo session stays in your tab. The self-hosted edition runs the restricted worker on demand, stores sessions in SQLite, and supports free English input with OpenAI.

## Run the native edition

From a clean checkout with Docker and Docker Compose, run:

```sh
docker compose up --build
```

Open http://localhost:8000. Guided diagnosis and the demo work with no API key. The service binds to loopback. Its health check is available at /api/health. To enable live AI, copy .env.example to .env and configure an authorized server-side OpenAI key, model gpt-6.2-sol and a positive GLOBAL_REQUEST_LIMIT. The sample defaults to zero live requests. The v0.2.1 free-input path uses up to two calls for interpretation and composition. Keep the data volume across restarts to retain the deployment-wide usage ledger.

For local development, use non-root Linux with libseccomp2, Python 3.10 and Node 22. Install the locked dependencies and run:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.lock
npm ci --prefix frontend
npm --prefix frontend run build
python -m uvicorn backend.api:app --port 8000
```

## Verification and evaluation

```sh
python -m unittest discover -s backend/tests -v
python -m unittest discover -s tests -v
python -m benchmarks.run
python -m benchmarks.paired
```

For real-browser tests, install Chromium with `python -m playwright install --with-deps chromium` and run `DEMO_URL=http://localhost:8000 PYTHONPATH=. python tests/browser_flow.py` against the running service. The opt-in live commands and synthetic examples are documented in [AI usage](docs/AI_USAGE.md). CI runs the container, checks readiness, builds the static edition and exercises the browser flows.

The paired experiment ran 27,500 attempts across 5,500 synthetic scenarios. Among 5,000 in-family cases, adaptive selection recovered the intended rule 4,484 times at 2.57 questions per attempt. Random selection recovered it 4,175 times at 4.12 questions. The adaptive method classified all 100 mixed-copy cases as a single rule. [Methods, raw data, plots and limitations](docs/BENCHMARK.md).

## Scope and sources

Eight single-deviation rules plus correct Python semantics cover list assignment, aliasing, slicing, append and concatenation. Diagnostic sessions use the eligible subset of these models. The benchmark freezes this release’s scope. Durable learning and human diagnostic accuracy have not been measured.

- [Requirements and acceptance evidence](docs/REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md), [registry and witnesses](docs/MENTAL_MODELS.md) and [limitations](docs/LIMITATIONS.md)
- [Security and privacy](docs/SECURITY.md), [third-party notices](docs/NOTICES.md) and [AI assistance](docs/AI_USAGE.md)
- [Approved master specification](docs/MINDDEBUGGER_MASTER_SPEC.md), [ADR register](docs/adr/README.md) and [Devpost review draft](docs/DEVPOST.md)

Original project code is MIT licensed.
