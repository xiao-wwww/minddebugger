# Walkthrough

[Watch the actual recorded interaction](https://xiao-wwww.github.io/minddebugger/walkthrough.webm). The English captions identify the scripted learner. The recording exercises a live OpenAI-enabled self-hosted session. The separately hosted public interactive edition uses its curated corpus.

1. In **Free diagnosis**, enter the linked-name rule in English. The service requests an interpretation and template instances. [Inspected live response sample](evidence/live.json).
2. Read the next program and predict what the linked-name rule implies. Candidate names and correct outputs remain hidden in this phase. The right panel shows aggregate uncertainty and expected information gain. [Diagnosis screenshot](evidence/diagnosis.png).
3. At the witness, step through assignment and rebinding. The name edges separate while the first list remains accessible. Compare the observed prediction and real output. [Trace screenshot](evidence/trace.png).
4. Restate the corrected rule and answer three fresh exercises. The report records every attempt, including incorrect answers. [Report screenshot](evidence/report.png).
5. Open the synthetic evaluation for all denominators, including abstentions, and inspect the observed mixed-rule failure. [Benchmark](BENCHMARK.md).

To reproduce the recording with an authorized native API session, set DEMO_URL to the service URL and run `PYTHONPATH=. python tests/record_walkthrough.py` after installing Playwright Chromium. Captions are overlaid on actual browser activity. The public demo can be verified without live credentials using tests/public_demo.py.
