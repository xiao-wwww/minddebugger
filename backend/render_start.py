"""Start Render's single public instance; schema setup is a separate keyless deploy."""

import os

import uvicorn

from . import public_budget


def prepare():
    if os.getenv("PUBLIC_LIVE_MODE") != "1" or not os.getenv(
        "PUBLIC_LEDGER_DATABASE_URL"
    ):
        raise RuntimeError("Public deployment requires its persistent budget database.")
    if os.getenv("PUBLIC_LEDGER_SETUP") == "1":
        if os.getenv("OPENAI_API_KEY") or os.getenv("GLOBAL_REQUEST_LIMIT", "0") != "0":
            raise RuntimeError(
                "Ledger setup requires a disabled provider and an empty key."
            )
        # Presence is sufficient even if an existing ledger is stopped or exhausted.
        # Only a missing relation permits creation; connection errors must fail closed.
        with public_budget.transaction() as execute:
            exists = execute("SELECT to_regclass('public.budget')").fetchone()[0]
            history = execute("SELECT to_regclass('public.reservations')").fetchone()[0]
        if bool(exists) != bool(history):
            raise RuntimeError("Incomplete ledger. Restore its original history.")
        if not exists:
            public_budget.initialize(300, 200000, 30)


if __name__ == "__main__":
    prepare()
    uvicorn.run(
        "backend.api:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        access_log=False,
        proxy_headers=False,
    )
