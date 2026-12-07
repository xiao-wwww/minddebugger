"""Locate displayed programs in the allowed DSL for the labeled AL01 recording."""

from itertools import product

from backend.engine import admit
from backend.program import DIAGNOSTIC, READS, STEPS, compile_program, experiment


def linked_name_answer(source):
    for family in DIAGNOSTIC:
        for seed in range(1, 91):
            if compile_program(experiment(family, seed)) == source:
                return admit(family, seed)["predictions"]["AL01"]
    lines = source.splitlines()
    read = "".join(line[6:-1] for line in lines if line.startswith("print("))
    length = len(lines) - len(read) - 2
    if read not in READS or length not in (1, 2):
        raise ValueError("Unrecognized experiment")
    for shape, binding in product(("flat", "nested"), ("alias", "slice")):
        for changes in product(STEPS, repeat=length):
            family = "/".join(
                ["v2", "assignment_aliasing", shape, binding, *changes, read]
            )
            try:
                candidate = compile_program(experiment(family))
            except ValueError:
                continue
            if candidate == source:
                return admit(family)["predictions"]["AL01"]
    raise ValueError("Displayed program is outside the scripted learner's scope")
