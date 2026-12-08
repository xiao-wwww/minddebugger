"""Closed template-slot DSL v1. All statement tuples originate in this module."""

import ast
import copy
import hashlib
import json
from functools import lru_cache


# Operations: literal, alias, slice, append (depth), replace first item, print.
PROGRAMS = {
    "outer": "flat a;alias b a;append b;print a",
    "inner": "nested a;alias b a;inner b;print a",
    "rebind": "flat a;alias b a;fresh b;print a",
    "detach": "nested a;alias b a;fresh a;append b;print a;print b",
    "replace": "nested a;alias b a;replace b;print a",
    "chain": "nested a;alias b a;alias c b;inner c;append b;print a",
    "slice_outer": "flat a;slice b a;append b;print a",
    "slice_inner": "nested a;slice b a;inner b;print a",
    "slice_chain": "nested a;slice b a;alias c b;inner c;append c;print a;print b",
    "slice_replace": "nested a;slice b a;replace b;print a",
    "transfer_basic": "flat a;alias b a;fresh b;print b;print a",
    "transfer_deep": "nested a;alias b a;inner a;print b;print a",
    "transfer_shallow": "flat a;alias b a;append a;print b;print a",
    "transfer_slice": "flat a;slice b a;append a;print b;print a",
    "transfer_nested_slice": "nested a;slice b a;inner a;print b;print a",
    "transfer_order": "nested a;alias b a;inner a;fresh a;print b;print a",
    "transfer_slice_order": "nested a;slice b a;inner b;append a;print b;print a",
    "transfer_assign_order": "nested a;alias b a;replace a;inner b;print a;print b",
    "transfer_assign_slice": "nested a;alias b a;slice c b;inner c;append b;print a;print b;print c",
    "transfer_mixed": "nested a;alias b a;slice c b;inner c;fresh b;append a;print a;print b;print c",
}
DIAGNOSTIC = tuple(k for k in PROGRAMS if not k.startswith("transfer_"))
MUTATION_PROGRAMS = {
    "append_value": "flat a;returned b a;print b",
    "append_state": "flat a;returned b a;print a;print b",
    "append_alias": "flat a;alias b a;append b;print a",
    "plus_state": "flat a;plus b a;print a",
    "plus_alias": "flat a;plus b a;append b;print a;print b",
    "append_plus": "flat a;plus b a;returned c b;print a;print c",
    "transfer_return": "flat a;returned b a;print b;print a",
    "transfer_concat": "nested a;plus b a;print b;print a",
    "transfer_mut_order": "flat a;append a;plus b a;returned c b;print c;print a",
    "transfer_mut_combined": "flat a;alias c a;plus b c;returned c a;print a;print b;print c",
}
MUTATION = tuple(k for k in MUTATION_PROGRAMS if not k.startswith("transfer_"))
PROGRAMS.update(MUTATION_PROGRAMS)
TRANSFER = tuple(k for k in PROGRAMS if k.startswith("transfer_"))
RULES = {
    "H00": (
        "Python bindings",
        "Names refer to objects. Assignment binds a name. A full list slice creates a new outer list.",
    ),
    "AS01": (
        "Recursive copy on assignment",
        "Assigning an existing list binds the new name to that same list, including its nested objects.",
    ),
    "AS02": (
        "Outer copy on assignment",
        "Name-to-name assignment shares the outer list. Appending through either name changes that list.",
    ),
    "AL01": (
        "Permanently linked names",
        "Rebinding changes only the assigned name. Other names keep their existing bindings.",
    ),
    "AL02": (
        "Slice shares the outer list",
        "A full slice creates a new outer list. Adding or replacing its elements leaves the original outer list intact.",
    ),
    "AL03": (
        "Slice copies nested lists recursively",
        "A full slice shares references to the nested lists. Mutating a shared nested object is visible through both outer lists.",
    ),
}
MODELS = tuple(RULES)
RULES.update(
    {
        "MU01": (
            "Append returns the same list",
            "Append changes the list and returns None.",
        ),
        "MU02": (
            "Append returns an appended copy",
            "Append mutates its receiver in place and returns None.",
        ),
        "MU03": (
            "Concatenation changes the left list",
            "List addition creates a new outer list. The left operand retains its contents.",
        ),
    }
)
SCOPES = {
    "assignment_aliasing": MODELS,
    "list_mutation": ("H00", "MU01", "MU02", "MU03"),
}
POOLS = {"assignment_aliasing": DIAGNOSTIC, "list_mutation": MUTATION}

# Closed operation vocabulary for compositional proposals. Serialized family
# IDs carry the plan so a fresh worker can validate it without mutable state.
STEPS = {
    "append_a": "append a",
    "append_b": "append b",
    "inner_a": "inner a",
    "inner_b": "inner b",
    "replace_a": "replace a",
    "replace_b": "replace b",
    "rebind_a": "fresh a",
    "rebind_b": "fresh b",
    "return_a": "returned c a",
    "return_b": "returned c b",
    "plus_a": "plus c a",
    "plus_b": "plus c b",
}
READS = {
    "a": "print a",
    "b": "print b",
    "c": "print c",
    "ab": "print a;print b",
    "ba": "print b;print a",
    "ac": "print a;print c",
    "bc": "print b;print c",
}


@lru_cache(maxsize=512)
def composed_program(family):
    fields = family.split("/")
    if len(fields) not in (6, 7) or fields[0] != "v2":
        raise ValueError("Invalid experiment plan")
    _, scope, shape, binding, *tail = fields
    changes, read = tail[:-1], tail[-1]
    allowed = {
        "assignment_aliasing": ("alias", "slice"),
        "list_mutation": ("alias", "plus"),
    }
    if (
        scope not in allowed
        or shape not in ("flat", "nested")
        or binding not in allowed[scope]
        or read not in READS
    ):
        raise ValueError("Unsupported plan slots")
    if any(k not in STEPS for k in changes):
        raise ValueError("Unsupported change")
    if scope == "assignment_aliasing" and any(
        k.startswith(("return_", "plus_")) for k in changes
    ):
        raise ValueError("Operation outside concept scope")
    if "c" in read and not any(k.startswith(("return_", "plus_")) for k in changes):
        raise ValueError("Observation uses an unbound name")
    text = ";".join(
        [shape + " a", binding + " b a", *(STEPS[k] for k in changes), READS[read]]
    )
    # Literal values never affect types. Check the same alias/rebind semantics
    # used by prediction before admitting a plan to the restricted worker.
    statements = [line.split() for line in text.split(";")]
    for model in SCOPES[scope]:
        _evaluate(statements, 1, model)
    return text


def partition(predictions):
    """Outcome equality groups, invariant to printed literal values."""
    return tuple(
        sorted(
            tuple(sorted(m for m, v in predictions.items() if v == out))
            for out in set(predictions.values())
        )
    )


def validate(spec):
    if type(spec) is not dict or set(spec) != {"version", "family", "seed"}:
        raise ValueError("Expected version, family and seed")
    if type(spec["version"]) is not int or spec["version"] not in (1, 2):
        raise ValueError("Unsupported DSL version")
    if type(spec["family"]) is not str or len(spec["family"]) > 120:
        raise ValueError("Invalid family")
    if spec["version"] == 2:
        composed_program(spec["family"])
    elif spec["family"] not in PROGRAMS:
        raise ValueError("Unsupported template family")
    if type(spec["seed"]) is not int or not 1 <= spec["seed"] <= 90:
        raise ValueError("Seed outside integer bounds")
    return spec


def experiment(family, seed=1):
    return validate(
        dict(
            version=2 if isinstance(family, str) and family.startswith("v2/") else 1,
            family=family,
            seed=seed,
        )
    )


def identifier(spec):
    return hashlib.sha256(
        json.dumps(validate(spec), sort_keys=True).encode()
    ).hexdigest()[:20]


def operations(spec):
    family = validate(spec)["family"]
    text = composed_program(family) if spec["version"] == 2 else PROGRAMS[family]
    return [line.split() for line in text.split(";")]


def compile_program(spec):
    lines = []
    n = spec["seed"]
    for op, target, *args in operations(spec):
        if op in ("flat", "nested", "fresh"):
            value = {"flat": [n], "nested": [[n]], "fresh": [n + 2]}[op]
            line = f"{target} = {value!r}"
        elif op in ("alias", "slice"):
            line = f"{target} = {args[0]}" + ("[:]" if op == "slice" else "")
        elif op in ("append", "inner"):
            name = target + ("[0]" if op == "inner" else "")
            line = f"{name}.append({n + 1})"
        elif op == "replace":
            line = f"{target}[0] = [{n + 2}]"
        elif op == "returned":
            line = f"{target} = {args[0]}.append({n + 1})"
        elif op == "plus":
            line = f"{target} = {args[0]} + [{n + 2}]"
        elif op == "print":
            line = f"print({target})"
        else:
            raise ValueError("Unknown statement")
        lines.append(line)
    source = "\n".join(lines)
    allowed = (
        ast.Module,
        ast.Assign,
        ast.Expr,
        ast.Name,
        ast.Constant,
        ast.Call,
        ast.Attribute,
        ast.Subscript,
        ast.Slice,
        ast.List,
        ast.Store,
        ast.Load,
        ast.BinOp,
        ast.Add,
    )
    for node in ast.walk(ast.parse(source)):
        if type(node) not in allowed:
            raise ValueError("Unsupported syntax")
        if isinstance(node, ast.Name) and node.id not in ("a", "b", "c", "print"):
            raise ValueError("Unknown name")
        if isinstance(node, ast.Attribute) and node.attr != "append":
            raise ValueError("Unknown method")
    return source


def predict(spec, model):
    if model not in RULES:
        raise ValueError("Unsupported model")
    return _evaluate(operations(spec), spec["seed"], model)


def _evaluate(statements, n, model):
    names, groups, output = {}, {}, []
    for op, name, *rest in statements:
        if op in ("flat", "nested", "fresh", "alias", "slice"):
            if op == "alias":
                source = rest[0]
                value = names[source]
                if model == "AS01":
                    value = copy.deepcopy(value)
                if model == "AS02":
                    value = value.copy()
                if model == "AL01":
                    joined = groups.get(source, {source}) | groups.get(name, {name})
                    for member in joined:
                        groups[member] = joined
            elif op == "slice":
                source = names[rest[0]]
                value = source if model == "AL02" else source[:]
                if model == "AL03":
                    value = copy.deepcopy(source)
            else:
                value = {"flat": [n], "nested": [[n]], "fresh": [n + 2]}[op]
            for member in groups.get(name, {name}):
                names[member] = value
        elif op == "replace":
            names[name][0] = [n + 2]
        elif op == "plus":
            source = names[rest[0]]
            if model == "MU03":
                source.append(n + 2)
                names[name] = source
            else:
                names[name] = source + [n + 2]
        elif op == "returned":
            source = names[rest[0]]
            if model == "MU02":
                names[name] = source + [n + 1]
            else:
                source.append(n + 1)
                names[name] = source if model == "MU01" else None
        elif op == "print":
            output.append(str(names[name]))
        else:
            target = names[name][0] if op == "inner" else names[name]
            if not isinstance(target, list):
                raise ValueError("Append requires a list in every applicable model")
            if model != "MU02":
                target.append(n + 1)
    return "\n".join(output)
