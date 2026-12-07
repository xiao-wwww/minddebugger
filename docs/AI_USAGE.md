# AI usage and evidence

The entrant supplied the product direction and approved architecture. Codex assisted with implementation, tests, repository setup and documentation during the event. The project uses pre-existing open-source tools and the OpenAI API. The synthetic learner and the benchmark have no human participant data.

The service uses the official OpenAI Python SDK and Responses API. The authorized model is `gpt-6.2-sol`. Prompt version 1 supports three operations. Understand maps English input to the registered scope or requests clarification. Generate selects and fills constrained template slots. Explain selects an evidence focus, verified repair fact and restatement prompt. The backend renders those selections beside actual interpreter evidence. All three operations require structured output.

[Actual synthetic interaction, model identifiers, latency and token counts](evidence/live.json). The inspected output neutrally restated linked-name rebinding. Three proposals passed validation. The resulting witness used the generated rebind instance. The selected correction matched the observed rule and the actual trace. This single interaction is an example, not a population estimate.

For WSL testing the SDK's HTTPS traffic was relayed by the host's curl client through the local system proxy to the official Responses endpoint. The checked-in adapter uses normal SDK transport. No service credential is distributed. For a live smoke test set the documented environment variables and run `PYTHONPATH=. python tests/live_smoke.py` with synthetic input.

The ledger reserves a call before sending, including failed calls. A single deployment permits at most 45 requests over its ledger lifetime, 850 output tokens per request, and bounded input. Offline mode has a zero request budget. Keep the ledger on durable storage when enabling live mode. Model availability was verified against the official API. [Model and pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol).
