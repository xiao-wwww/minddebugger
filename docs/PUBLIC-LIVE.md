# Public live operator controls

Use a single non-root native service behind HTTPS, with the data volume retained across restarts. Enable `PUBLIC_LIVE_MODE=1` on the live deployment. Supply the approved OpenAI key through the host's secret manager. `GLOBAL_REQUEST_LIMIT=0` disables the provider; a positive value enables it. The public ledger's request allowance controls lifetime use in public mode.

An operator must explicitly initialize an absent ledger with a separately authorized allocation. From the service environment use `python -m backend.public_budget initialize --cents <authorized-cents> --tokens <token-allowance> --requests <request-allowance>`. The process uses `PUBLIC_AI_LEDGER` on persistent storage. Initialization refuses an existing file. Never create a fresh ledger to recover from storage loss without reconciling the old allocation.

Before a provider call, one SQLite write transaction checks the persistent stop flag, remaining money, tokens, request count, per-session count and rolling global rate. It reserves a conservative amount for the complete request schema and input plus framing and up to 850 output tokens. Failed requests consume the reservation. Model pricing assumptions are USD 12 per million input tokens and USD 60 per million output tokens on standard short context. Reservations measure local admission capacity; provider billing is separate. Recheck applicable pricing before enabling a host.

Emergency shutdown: run `python -m backend.public_budget stop` against the active ledger. Subsequent reservations fail across processes. Already dispatched requests may finish. Keep the offline Pages link available. No HTTP admin endpoint is exposed.

Before promotion, run a clean-browser live session on the actual host, verify the model and all three operations, restart with the same volume, and inspect the recorded charges. A local test or configured URL alone does not pass this gate.
