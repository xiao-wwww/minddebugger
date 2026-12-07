import itertools
import unittest
from backend import engine
from backend.program import DIAGNOSTIC, MODELS, PROGRAMS, experiment, predict, validate


class Core(unittest.TestCase):
    def test_hand_fixtures(self):
        fixtures = {
            "outer": ("[1, 2]", "[1]", "[1]", "[1, 2]", "[1, 2]", "[1, 2]"),
            "inner": (
                "[[1, 2]]",
                "[[1]]",
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1, 2]]",
            ),
            "rebind": ("[1]", "[1]", "[1]", "[3]", "[1]", "[1]"),
            "slice_outer": ("[1]", "[1]", "[1]", "[1]", "[1, 2]", "[1]"),
            "slice_inner": (
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1, 2]]",
                "[[1]]",
            ),
        }
        for f, outputs in fixtures.items():
            self.assertEqual(tuple(predict(experiment(f), m) for m in MODELS), outputs)
            self.assertEqual(engine.admit(f)["actual"]["stdout"], outputs[0])

    def test_pool(self):
        for family in PROGRAMS:
            for seed in (1, 90):
                question = engine.admit(family, seed)
                self.assertEqual(
                    question["predictions"]["H00"], question["actual"]["stdout"]
                )
        for a, b in itertools.combinations(MODELS, 2):
            self.assertTrue(
                any(
                    predict(experiment(f), a) != predict(experiment(f), b)
                    for f in DIAGNOSTIC
                )
            )

    def test_trace_identity(self):
        trace = engine.admit("slice_inner")["actual"]["trace"]
        step = trace[1]
        a, b = [step["bindings"][k]["ref"] for k in ("a", "b")]
        self.assertNotEqual(a, b)
        self.assertEqual(step["objects"][a], step["objects"][b])
        self.assertEqual(step["objects"][step["objects"][a][0]["ref"]], [1])

    def test_validation(self):
        base = experiment("outer")
        for edit in (
            {"family": "import os"},
            {"seed": True},
            {"seed": [1]},
            {"seed": 100},
            {"version": 2},
            {"source": "print(1)"},
            {"family": ["flat"]},
        ):
            with self.assertRaises(ValueError):
                validate(base | edit)

    def test_information_gain(self):
        prior = engine.uniform("abcd")
        for values, bits in (("1122", 1), ("1112", 0.811278124459), ("1111", 0)):
            q = {"predictions": dict(zip(prior, values))}
            self.assertAlmostEqual(engine.information(prior, q, 0), bits)
        mass, posterior = engine.condition(
            {"a": 0.2, "b": 0.8}, {"a": "1", "b": "2"}, "1", 3
        )
        self.assertAlmostEqual(mass, 0.22)
        self.assertAlmostEqual(posterior["a"], 0.18 / 0.22)

    def test_stopping(self):
        p = {"a": 0.95, "b": 0.05}
        for errors, n, count, result in (
            ([0, 1], 1, 1, "DIAGNOSING"),
            ([0, 2], 2, 2, "CONFIRMED"),
            ([4, 4], 4, 4, "UNKNOWN"),
            ([0, 0], 0, 8, "INSUFFICIENT_EVIDENCE"),
        ):
            self.assertEqual(
                engine.assess(p, dict(zip(p, errors)), n, count, False)[0], result
            )

    def test_diagnose_every_rule(self):
        pool = [engine.admit(f) for f in DIAGNOSTIC]
        for model in MODELS:
            prior, seen, errors = engine.uniform(), [], dict.fromkeys(MODELS, 0)
            while True:
                q, _ = engine.select(prior, pool, seen)
                seen.append(q["spec"]["family"])
                answer = q["predictions"][model]
                _, prior = engine.condition(
                    prior, q["predictions"], answer, len(engine.alphabet(q, prior))
                )
                errors = {
                    m: e + (q["predictions"][m] != answer) for m, e in errors.items()
                }
                status, top, _ = engine.assess(
                    prior,
                    errors,
                    len(seen),
                    len(seen),
                    not engine.select(prior, pool, seen),
                )
                if status != "DIAGNOSING":
                    break
            self.assertEqual(top, model)
            self.assertEqual(len(seen), len(set(seen)))
