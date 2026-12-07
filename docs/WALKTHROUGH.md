# Walkthrough

[Watch the actual recorded interaction](https://xiao-wwww.github.io/minddebugger/walkthrough.webm). The English captions identify the scripted learner. The recording exercises a live OpenAI-enabled self-hosted session. The separately hosted public interactive edition uses its curated corpus.

1. In **Free diagnosis**, enter the linked-name rule in English. The service requests an interpretation and template instances. [Inspected live response sample](evidence/live.json).
2. Read the next program and predict what the linked-name rule implies. Candidate names and correct outputs remain hidden in this phase. The right panel shows aggregate uncertainty and expected information gain. [Diagnosis screenshot](evidence/diagnosis.png).
3. At the witness, step through assignment and rebinding. The name edges separate while the first list remains accessible. Compare the observed prediction and real output. [Trace screenshot](evidence/trace.png).
4. Restate the corrected rule and answer three fresh exercises. The report records every attempt, including incorrect answers. [Report screenshot](evidence/report.png).
5. Open the synthetic evaluation for all denominators, including abstentions, and inspect the observed mixed-rule failure. [Benchmark](BENCHMARK.md).

The competition build has a [new English recording](evidence/v0.2/offline-walkthrough.webm), a [scripted browser receipt](evidence/v0.2/offline-browser.json), and [desktop](evidence/v0.2/repair-1440.png) and [mobile](evidence/v0.2/repair-390.png) repair screens. The new recording exercised a native server in Offline Demo Mode, including real trace playback and all three transfer exercises. The v0.1 live recording remains available above.

To reproduce, set `DEMO_URL` to a native service and run `PYTHONPATH=. python tests/record_walkthrough.py` with Playwright Chromium installed. With an authorized live deployment set `RECORD_LIVE=1`; the recorder requires successful interpretation, composition and explanation receipts and all three transfer results. Captions are overlaid on the browser. Use `tests/public_demo.py` for the independent public Pages flow.
