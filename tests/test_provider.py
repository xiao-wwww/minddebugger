import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from backend import provider, session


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
