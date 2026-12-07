"""Closed template-slot DSL v1. All statement tuples originate in this module."""
import ast
import copy
import hashlib
import json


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
    "transfer_mixed": "nested a;alias b a;slice c b;inner c;fresh b;append a;print a;print b;print c",
}
DIAGNOSTIC = tuple(k for k in PROGRAMS if not k.startswith("transfer_"))
TRANSFER = tuple(k for k in PROGRAMS if k.startswith("transfer_"))
RULES = {
    "H00": ("Python bindings", "Names refer to objects. Assignment binds a name. A full list slice creates a new outer list."),
    "AS01": ("Recursive copy on assignment", "Assigning an existing list binds the new name to that same list, including its nested objects."),
    "AS02": ("Outer copy on assignment", "Name-to-name assignment shares the outer list. Appending through either name changes that list."),
    "AL01": ("Permanently linked names", "Rebinding changes only the assigned name. Other names keep their existing bindings."),
    "AL02": ("Slice shares the outer list", "A full slice creates a new outer list. Adding or replacing its elements leaves the original outer list intact."),
    "AL03": ("Slice copies nested lists recursively", "A full slice shares references to the nested lists. Mutating a shared nested object is visible through both outer lists."),
}
MODELS = tuple(RULES)


def validate(spec):
    if type(spec) is not dict or set(spec) != {"version", "family", "seed"}:
        raise ValueError("Expected version, family and seed")
    if type(spec["version"]) is not int or spec["version"] != 1:
        raise ValueError("Unsupported DSL version")
    if type(spec["family"]) is not str or spec["family"] not in PROGRAMS:
        raise ValueError("Unsupported template family")
    if type(spec["seed"]) is not int or not 1 <= spec["seed"] <= 90:
        raise ValueError("Seed outside integer bounds")
    return spec


def experiment(family, seed=1):
    return validate(dict(version=1, family=family, seed=seed))


def identifier(spec):
    return hashlib.sha256(json.dumps(validate(spec), sort_keys=True).encode()).hexdigest()[:20]


def operations(spec):
    return [line.split() for line in PROGRAMS[validate(spec)["family"]].split(";")]


def compile_program(spec):
    lines = []
    n = spec["seed"]
    for op, target, *args in operations(spec):
        if op in ("flat", "nested", "fresh"):
            value = {"flat": [n], "nested": [[n]], "fresh": [n+2]}[op]
            line = f"{target} = {value!r}"
        elif op in ("alias", "slice"):
            line = f"{target} = {args[0]}" + ("[:]" if op == "slice" else "")
        elif op in ("append", "inner"):
            name = target + ("[0]" if op == "inner" else "")
            line = f"{name}.append({n+1})"
        elif op == "replace":
            line = f"{target}[0] = [{n+2}]"
        elif op == "print":
            line = f"print({target})"
        else:
            raise ValueError("Unknown statement")
        lines.append(line)
    source = "\n".join(lines)
    allowed = (ast.Module, ast.Assign, ast.Expr, ast.Name, ast.Constant, ast.Call,
               ast.Attribute, ast.Subscript, ast.Slice, ast.List, ast.Store, ast.Load)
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
    names, groups, output = {}, {}, []
    n = spec["seed"]
    for op, name, *rest in operations(spec):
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
                value = {"flat": [n], "nested": [[n]], "fresh": [n+2]}[op]
            for member in groups.get(name, {name}):
                names[member] = value
        elif op == "replace":
            names[name][0] = [n+2]
        elif op == "print":
            output.append(str(names[name]))
        else:
            target = names[name][0] if op == "inner" else names[name]
            target.append(n+1)
    return "\n".join(output)
