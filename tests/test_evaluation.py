import unittest

from backend.engine import SKIP
from backend.program import SCOPES
from benchmarks.fixtures import response
from benchmarks.run import play


class Elimination(unittest.TestCase):
    def test_ideal_rules_receive_independent_confirmation(self):
        for scope, models in SCOPES.items():
            for model in models:
                with self.subTest(scope=scope, model=model):
                    row = play(scope, model, 0, 144911, "elimination")
                    self.assertEqual(row["model"], model)
                    self.assertGreaterEqual(row["questions"], 2)
                    self.assertEqual(len({e[0] for e in row["events"]}), row["questions"])

    def test_singleton_can_be_contradicted_or_receive_no_confirmation(self):
        for answer in ("Other output", SKIP):
            def learner(family, choices, rng):
                return response(family, "AS02") if family == "slice_chain" else answer

            row = play("assignment_aliasing", "AS02", 0, 144911, "elimination", learner=learner)
            self.assertIsNone(row["model"])
            self.assertLessEqual(row["questions"], 8)
            if answer != SKIP:
                self.assertEqual(row["result"], "UNKNOWN")
