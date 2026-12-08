import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from backend import provider, session
from backend.program import SCOPES, RULES
import subprocess


class ProviderContracts(unittest.TestCase):
    def test_invalid_or_timeout_falls_back_without_session_evidence(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(
                os.environ,
                dict(
                    OPENAI_API_KEY="test-only",
                    OPENAI_MODEL="gpt-6.2-sol",
                    GLOBAL_REQUEST_LIMIT="2",
                    AI_LEDGER=tmp + "/ledger",
                ),
            ),
        ):
            s = session.create("free")
            sdk = MagicMock()
            sdk.__enter__.return_value = sdk
            sdk.responses.create.side_effect = [
                TimeoutError(),
                SimpleNamespace(
                    model="test",
                    usage=SimpleNamespace(input_tokens=1, output_tokens=1),
                    output_text='{"scope":"unknown","restatement":"x"}',
                ),
            ]
            with patch.object(provider, "client", return_value=sdk):
                for _ in range(3):
                    with self.assertRaises(ValueError):
                        provider.understand(s, "test")
            self.assertEqual(len(s["llm"]), 2)
            self.assertEqual([e["status"] for e in s["llm"]], ["failed", "failed"])
            self.assertEqual(s["events"], [])

    def test_invalid_proposal_count(self):
        s = session.create("free")
        response = provider.Generation(
            proposals=[
                provider.Proposal(family="bad", seed=2),
                provider.Proposal(family="outer", seed=3),
            ]
        )
        s["llm"].append({})
        with patch.object(provider, "call", return_value=response):
            provider.generate_slots(s, "test")
        self.assertEqual(s["llm"][-1], {"raw": 2, "valid": 1, "useful": 1})

    def test_composition_isolates_timeout_and_validates_each_plan(self):
        s = session.create("free")
        s["llm"].append({})
        plans = provider.Plans(proposals=[
            {"shape":"flat","binding":"alias","changes":["inner_b"],"read":"a"},
            {"shape":"nested","binding":"alias","changes":["append_b"],"read":"a"},
            {"shape":"nested","binding":"slice","changes":["inner_b","append_a"],"read":"ab"},
        ])
        admit = provider.admit
        def admission(family, seed=1):
            if family.endswith("/alias/append_b/a"):
                raise subprocess.TimeoutExpired("worker", 3)
            return admit(family, seed)
        with patch.object(provider, "call", return_value=plans), patch.object(provider, "admit", side_effect=admission):
            provider.generate(s, "An untrusted description cannot override the model or run source.")
        self.assertEqual(s["llm"][-1], {"raw":3, "valid":1, "useful":1})
        self.assertTrue(s["generation_review"][2]["admitted"])

    def test_repair_facts_for_every_model_and_old_session(self):
        for scope, models in SCOPES.items():
            for model in models[1:]:
                with self.subTest(model=model), patch.object(provider, "call", side_effect=AssertionError):
                    s = session.create("free", scope=scope)
                    while s["phase"] == "DIAGNOSING":
                        q = session.getq(s["current"])
                        session.answer(s, q["id"], q["predictions"][model])
                    s["explanation"] = "obsolete emphasis"
                    v = session.view(s)
                    self.assertEqual(v["patch"], RULES[model][1])
                    self.assertIn(v["witness"]["actual"]["stdout"], v["explanation"])
                    self.assertNotIn("obsolete", v["explanation"])
                    self.assertEqual(v["ai"], [])
