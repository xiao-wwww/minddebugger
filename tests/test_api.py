import concurrent.futures
import os
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.api import app, STARTS


class Api(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        settings = patch.dict(
            os.environ,
            {
                "MINDDEBUGGER_DB": self.tmp.name + "/sessions.sqlite",
                "GLOBAL_REQUEST_LIMIT": "0",
            },
        )
        settings.start()
        self.addCleanup(settings.stop)
        self.client = TestClient(app)
        STARTS.clear()

    def test_scoped_stale_and_deletion(self):
        start = self.client.post("/api/session", json={"mode": "guided"}).json()
        header = {"X-Session": start["token"]}
        s = start["workspace"]
        self.assertEqual(
            self.client.get(
                "/api/session", headers={"X-Session": "different"}
            ).status_code,
            404,
        )
        action = {
            "kind": "answer",
            "revision": 0,
            "question": s["question"]["id"],
            "value": "I don't know",
        }
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            result = list(
                pool.map(
                    lambda _: (
                        self.client.post(
                            "/api/action", headers=header, json=action
                        ).status_code
                    ),
                    range(2),
                )
            )
        self.assertEqual(sorted(result), [200, 409])
        self.assertEqual(
            self.client.get("/api/session", headers=header).json()["count"], 1
        )
        self.client.delete("/api/session", headers=header)
        self.assertEqual(
            self.client.get("/api/session", headers=header).status_code, 404
        )

    def test_input_bounds_and_free_fallback(self):
        for body in (
            {"mode": "free", "description": "A list"},
            {"mode": "demo", "posterior": [1]},
            {"mode": "bad"},
        ):
            self.assertEqual(
                self.client.post("/api/session", json=body).status_code, 422
            )

    def test_restart_preserves_old_report_and_uniform_prior(self):
        from backend import session

        state = session.create("demo")
        while state["phase"] == "DIAGNOSING":
            session.answer(state, session.view(state)["question"]["id"], "", True)
        session.stop(state)
        old = state["prior"].copy()
        session.restart(state)
        self.assertEqual(len(set(state["prior"].values())), 1)
        self.assertFalse(state["events"])
        self.assertNotIn("previous_attempt", session.view(state))
        session.stop(state)
        self.assertEqual(session.view(state)["previous_attempt"]["posterior"], old)
