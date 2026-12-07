import concurrent.futures
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import public_budget as budget


class PublicBudget(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        config = patch.dict(
            os.environ, {"PUBLIC_AI_LEDGER": str(Path(directory.name) / "live.sqlite")}
        )
        config.start()
        self.addCleanup(config.stop)

    def test_missing_ledger_stays_missing(self):
        self.assertFalse(budget.available())
        with self.assertRaises(ValueError):
            budget.reserve("s", 100)
        self.assertFalse(budget.path().exists())

    def test_atomic_cap(self):
        budget.initialize(100, 100000, 1)

        def try_reserve(i):
            try:
                budget.reserve(str(i), 100)
                return True
            except ValueError:
                return False

        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            self.assertEqual(sum(pool.map(try_reserve, range(6))), 1)
        with self.assertRaises(FileExistsError):
            budget.initialize(100, 100000, 10)

    def test_emergency_stop(self):
        budget.initialize(100, 100000, 10)
        self.assertTrue(budget.available())
        budget.reserve("s", 100)
        budget.stop()
        self.assertFalse(budget.available())
        with self.assertRaises(ValueError):
            budget.reserve("fresh-session", 100)

    def test_money_tokens_session_and_rate(self):
        for cents, tokens, cap in [(1, 100000, "cost"), (100, 1, "tokens")]:
            with self.subTest(cap=cap):
                budget.initialize(cents, tokens, 10)
                with self.assertRaises(ValueError):
                    budget.reserve("s", 100)
                budget.path().unlink()
        budget.initialize(100, 100000, 10)
        for _ in range(3):
            budget.reserve("s", 100)
        with self.assertRaises(ValueError):
            budget.reserve("s", 100)
        with (
            patch.dict(os.environ, {"LIVE_CALLS_PER_MINUTE": "3"}),
            self.assertRaises(ValueError),
        ):
            budget.reserve("other", 100)

    def test_three_dollar_public_ceiling(self):
        with self.assertRaises(ValueError):
            budget.initialize(301, 200000, 30)


@unittest.skipUnless(
    os.getenv("TEST_PUBLIC_LEDGER_URL"), "Requires disposable Postgres"
)
class PostgresBudget(unittest.TestCase):
    def test_restart_and_atomic_admission(self):
        import psycopg
        from backend.render_start import prepare

        url = os.environ["TEST_PUBLIC_LEDGER_URL"]
        # This suite runs on a fresh dedicated CI database.
        with patch.dict(
            os.environ,
            {
                "PUBLIC_LEDGER_DATABASE_URL": url,
                "PUBLIC_LIVE_MODE": "1",
                "PUBLIC_LEDGER_SETUP": "1",
                "GLOBAL_REQUEST_LIMIT": "0",
                "OPENAI_API_KEY": "",
            },
        ):
            self.assertFalse(budget.available())
            prepare()
            self.assertTrue(budget.available())

            def attempt(_):
                try:
                    budget.reserve("one-session", 100)
                    return True
                except ValueError:
                    return False

            with concurrent.futures.ThreadPoolExecutor(6) as pool:
                self.assertEqual(sum(pool.map(attempt, range(8))), 3)
            prepare()
            self.assertFalse(attempt(None))
            with psycopg.connect(url) as db:
                balance = db.execute("SELECT money FROM budget").fetchone()[0]
                charged = db.execute(
                    "SELECT sum(microdollars) FROM reservations"
                ).fetchone()[0]
                self.assertEqual(balance + charged, 3_000_000)
            budget.stop()
            prepare()
            self.assertFalse(budget.available())
            with (
                patch.dict(os.environ, {"GLOBAL_REQUEST_LIMIT": "30"}),
                self.assertRaises(RuntimeError),
            ):
                prepare()
