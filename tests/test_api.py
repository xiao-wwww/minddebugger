import concurrent.futures
import os
import json
import threading
import time
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.api import app
from backend import api, engine, provider, session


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

    def test_paid_preflight_and_last_slot_are_atomic(self):
        ready, resume = threading.Event(), threading.Event()
        def understand(s, text):
            ready.set()
            if not resume.wait(5):
                raise AssertionError("Second request did not complete")
            return provider.Interpretation(scope="list_mutation", restatement="Append")

        with (patch.object(provider, "understand", side_effect=understand) as understood,
              patch.object(provider, "generate") as generated):
            body = {"mode":"free", "description":"   "}
            self.assertEqual(self.client.post("/api/session", json=body).status_code, 422)
            understood.assert_not_called()
            with api.database() as db:
                db.executemany("INSERT INTO sessions VALUES(?,?,?)",
                               ((str(i), "{}", time.time()+60) for i in range(499)))
            body["description"] = "What does append return?"
            with concurrent.futures.ThreadPoolExecutor(1) as pool:
                first = pool.submit(self.client.post, "/api/session", json=body)
                try:
                    self.assertTrue(ready.wait(3))
                    self.assertEqual(self.client.post("/api/session", json=body).status_code, 429)
                finally:
                    resume.set()
                self.assertEqual(first.result().status_code, 200)
            self.assertEqual(understood.call_count, 1)
            self.assertEqual(generated.call_count, 1)

    def test_invalid_composition_keeps_live_session_and_receipts(self):
        def mock_call(s, operation, schema, *args):
            s["llm"].append({"operation":operation, "status":"ok"})
            if operation == "understand":
                return schema(scope="assignment_aliasing", restatement="Rebinding")
            return schema(proposals=[
                {"shape":"nested","binding":"alias","changes":["rebind_b","inner_a"],"read":"a"},
            ])
        with patch.object(provider, "call", side_effect=mock_call):
            r = self.client.post("/api/session", json={"mode":"free","description":"Rebinding"})
        self.assertEqual(r.status_code, 200, r.text)
        token, workspace = r.json()["token"], r.json()["workspace"]
        self.assertEqual(workspace["ai"][-1]["useful"], 0)
        with api.database() as db:
            state = api.fetch(db, api.owner(token))
        self.assertEqual(state["generation_review"][0]["reason"], "invalid_or_execution_failure")
        while workspace["phase"] == "DIAGNOSING":
            q = session.getq(state["current"])
            workspace = self.client.post("/api/action", headers={"X-Session":token}, json={
                "revision": workspace["revision"], "kind":"answer", "question":q["id"],
                "value": q["predictions"]["AL01"],
            }).json()
            with api.database() as db:
                state = api.fetch(db, api.owner(token))
        self.assertEqual(workspace["model"], "AL01")
        self.assertEqual([v["operation"] for v in workspace["ai"]], ["understand","compose_v2"])
        self.assertIn("explanation", workspace)

    def test_slow_admission_allows_read_and_delete_without_resurrection(self):
        start = self.client.post("/api/session", json={"mode":"guided"}).json()
        headers = {"X-Session":start["token"]}
        self.client.post("/api/action", headers=headers, json={"kind":"stop","revision":0})
        entered, release = threading.Event(), threading.Event()
        def delayed(f, seed):
            if seed == 2:
                entered.set()
                if not release.wait(4):
                    raise AssertionError("Reader blocked on worker")
            return engine.admit(f, seed)
        with patch.object(session, "admit", side_effect=delayed), concurrent.futures.ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.client.post, "/api/action", headers=headers, json={"kind":"restart","revision":1})
            try:
                self.assertTrue(entered.wait(3))
                current = self.client.get("/api/session", headers=headers)
                self.assertEqual(current.json()["phase"], "COMPLETED")
                self.assertEqual(self.client.delete("/api/session", headers=headers).status_code, 200)
            finally:
                release.set()
            self.assertEqual(future.result().status_code, 404)
        self.assertEqual(self.client.get("/api/session", headers=headers).status_code, 404)

    def test_json_media_and_stream_bounds(self):
        data = json.dumps({"mode":"guided"}).encode()
        for media in ("Application/JSON", "application/json ; charset=utf-8"):
            headers = {"Content-Type": media}
            self.assertEqual(self.client.post("/api/session", content=iter([data]), headers=headers).status_code, 200)
        headers = {"Content-Type":"application/json"}
        self.assertEqual(self.client.post("/api/session", content=iter([data, b" "*(12000-len(data))]), headers=headers).status_code, 200)
        self.assertEqual(self.client.post("/api/session", content=iter([data, b" "*(12001-len(data))]), headers=headers).status_code, 413)
        self.assertEqual(self.client.post("/api/session", content=data, headers={"Content-Type":"text/plain"}).status_code, 415)

    def test_trusted_peer_and_shared_network(self):
        from starlette.requests import Request
        from starlette.responses import Response
        def identity(peer, header):
            request = Request({"type":"http","client":(peer,123),"headers":[(b"x-forwarded-for",header),
                                (b"cf-connecting-ip",header)]})
            return api.audience(request, Response())
        with patch.dict(os.environ, {"RENDER":"", "PUBLIC_LIVE_MODE":"1"}):
            network, visitor = identity("192.0.2.10", b"198.51.100.1")
            same, second = identity("192.0.2.10", b"198.51.100.2")
            self.assertEqual(network, same)
            self.assertNotEqual(visitor, second)
            self.assertNotEqual(network, identity("192.0.2.11", b"198.51.100.1")[0])
        with patch.dict(os.environ, {"RATE_LIMIT_PER_MINUTE":"4"}):
            api.claim_slot("a", network, visitor)
            with self.assertRaises(api.HTTPException) as blocked:
                api.claim_slot("b", network, visitor)
            self.assertEqual(blocked.exception.status_code, 429)
            api.claim_slot("c", network, second)
            api.claim_slot("d", "other", "third")

    def test_clarification_releases_slot_without_preparing_a_pool(self):
        with patch.object(session, "create") as create:
            for scope in ("clarify", "unsupported"):
                result = provider.Interpretation(scope=scope, restatement="mock")
                with patch.object(provider, "understand", return_value=result):
                    r = self.client.post("/api/session", json={"mode":"free", "description":"An example"})
                self.assertEqual(r.status_code, 422)
            create.assert_not_called()
        with api.database() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM sessions").fetchone()[0], 0)

    def test_public_start_uses_durable_admission_before_mock_sdk(self):
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        from backend import public_budget

        settings = {
            "PUBLIC_LIVE_MODE": "1",
            "PUBLIC_LEDGER_DATABASE_URL": "",
            "PUBLIC_AI_LEDGER": self.tmp.name + "/disposable-ledger",
            "RATE_LIMIT_PER_MINUTE": "4",
        }
        sdk = MagicMock()
        sdk.__enter__.return_value = sdk
        usage = SimpleNamespace(input_tokens=5, output_tokens=5)
        sdk.responses.create.side_effect = [
            SimpleNamespace(model="mock", usage=usage, output_text=json.dumps({
                "scope":"list_mutation", "restatement":"Append return values",
            })),
            SimpleNamespace(model="mock", usage=usage, output_text=json.dumps({
                "proposals":[{"shape":"flat","binding":"alias","changes":["append_a"],"read":"a"}],
            })),
        ]
        with (patch.dict(os.environ, settings), patch.object(provider, "enabled", return_value=True),
              patch.object(provider, "client", return_value=sdk), TestClient(app, base_url="https://testserver") as client):
            public_budget.initialize(300,200000,30)
            body = {"mode":"free", "description":"What value does append return?"}
            first = client.post("/api/session", json=body)
            self.assertEqual(first.status_code, 200, first.text)
            blocked = client.post("/api/session", json=body)
            self.assertEqual(blocked.status_code, 429)
            self.assertEqual(sdk.responses.create.call_count, 2)
            self.assertEqual(public_budget.audit()["reservations"], 2)
            self.assertEqual(len(first.json()["workspace"]["ai"]), 2)
