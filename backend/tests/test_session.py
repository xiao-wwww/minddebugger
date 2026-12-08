import unittest
from backend import session
from backend.engine import SKIP


class Sessions(unittest.TestCase):
    def test_each_transfer_level_exposes_target_rule(self):
        from backend.program import SCOPES

        for scope, models in SCOPES.items():
            for model in models[1:]:
                state = dict(model=model, scope=scope, attempts=1)
                for level in (1, 2, 3):
                    session.transfer(state, level)
                    q = session.getq(state["current"])
                    self.assertNotEqual(
                        q["predictions"][model], q["actual"]["stdout"], (model, level)
                    )

    def test_hidden_and_stale(self):
        s = session.create("guided")
        public = session.view(s)
        self.assertFalse({"model", "posterior", "witness", "fit"} & public.keys())
        self.assertEqual(set(public["question"]), {"id", "choices", "source", "origin"})
        with self.assertRaises(ValueError):
            session.answer(s, "stale", SKIP)
        with self.assertRaises(ValueError):
            session.answer(s, public["question"]["id"], "", True)
        self.assertFalse(s["events"])

    def test_skip_and_end(self):
        s = session.create("demo")
        prior = s["prior"].copy()
        session.answer(s, session.view(s)["question"]["id"], SKIP)
        self.assertEqual(prior, s["prior"])
        session.stop(s)
        self.assertEqual(s["result"], "INSUFFICIENT_EVIDENCE")
        with self.assertRaises(ValueError):
            session.answer(s, "expired", SKIP)
        with self.assertRaises(ValueError):
            session.retry(s)
        session.restart(s)
        with self.assertRaises(ValueError):
            session.repair(s, "out of phase")
        session.stop(s)
        with self.assertRaises(ValueError):
            session.restart(s)

    def test_failed_transfer_preserved(self):
        s = session.create("demo")
        while s["phase"] == "DIAGNOSING":
            session.answer(s, session.view(s)["question"]["id"], "", True)
        session.repair(s, "One name changes.")
        for _ in range(3):
            session.answer(s, session.view(s)["question"]["id"], SKIP)
        self.assertEqual(session.view(s)["verification"], "Transfer needs practice")
        session.retry(s)
        self.assertEqual(s["restatement"], "One name changes.")
        session.repair(s, "Try again.")
        self.assertEqual(len(s["tests"]), 3)
        self.assertEqual(s["attempts"], 2)
