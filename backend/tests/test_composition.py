import unittest

from backend.engine import admit
from backend.program import experiment


class Composition(unittest.TestCase):
    def test_nested_slice_compares_both_outer_and_inner_identity(self):
        question = admit("v2/assignment_aliasing/nested/slice/inner_b/append_a/ab")
        self.assertEqual(question["actual"]["stdout"], "[[1, 2], 2]\n[[1, 2]]")
        self.assertEqual(question["predictions"]["AL02"], "[[1, 2], 2]\n[[1, 2], 2]")
        self.assertEqual(question["predictions"]["AL03"], "[[1], 2]\n[[1, 2]]")
        self.assertEqual(question["spec"]["version"], 2)

    def test_closed_grammar_and_execution_failure(self):
        for bad in (
            "v2/list_mutation/flat/exec/append_a/ab",
            "v2/assignment_aliasing/flat/alias/return_b/ac",
            "v2/assignment_aliasing/nested/alias/inner_b/ac",
        ):
            with self.assertRaises(ValueError):
                experiment(bad)
        for plan in (
            "flat/alias/inner_b/a",
            "nested/alias/rebind_a/inner_a/a",
            "nested/alias/rebind_b/inner_a/a",
            "nested/alias/rebind_a/inner_b/b",
            "flat/alias/replace_a/inner_b/b",
        ):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                experiment("v2/assignment_aliasing/" + plan)
        experiment("v2/assignment_aliasing/flat/alias/replace_a/inner_a/a")
