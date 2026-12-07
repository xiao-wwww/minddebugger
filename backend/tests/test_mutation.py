import itertools
import unittest
from backend import session
from backend.engine import admit
from backend.program import MUTATION, SCOPES


class Mutation(unittest.TestCase):
    def test_independent_witnesses(self):
        rows = {
            "append_value": ["None", "[1, 2]", "[1, 2]", "None"],
            "append_state": [
                "[1, 2]\nNone",
                "[1, 2]\n[1, 2]",
                "[1]\n[1, 2]",
                "[1, 2]\nNone",
            ],
            "append_alias": ["[1, 2]", "[1, 2]", "[1]", "[1, 2]"],
            "plus_state": ["[1]", "[1]", "[1]", "[1, 3]"],
        }
        for f, expected in rows.items():
            self.assertEqual(list(admit(f)["predictions"].values()), expected)
        for a, b in itertools.combinations(SCOPES["list_mutation"], 2):
            self.assertTrue(
                any(
                    admit(f)["predictions"][a] != admit(f)["predictions"][b]
                    for f in MUTATION
                )
            )

    def test_each_rule_through_transfer(self):
        for m in SCOPES["list_mutation"]:
            s = session.create("guided", scope="list_mutation")
            while s["phase"] == "DIAGNOSING":
                q = session.getq(s["current"])
                session.answer(s, q["id"], q["predictions"][m])
            self.assertEqual(s["model"], m)
            if m != "H00":
                session.repair(s, "test")
                for _ in range(3):
                    q = session.getq(s["current"])
                    session.answer(s, q["id"], q["actual"]["stdout"])
                self.assertEqual(session.view(s)["verification"], "Verified in Session")
