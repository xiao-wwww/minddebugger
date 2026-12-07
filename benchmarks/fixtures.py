"""Manually worked, independent answer table for seed 1. No evaluator import."""

# Listed overrides change the baseline column; every other rule retains it.
ROWS = {
    "outer": ("[1, 2]", {"AS01": "[1]", "AS02": "[1]"}),
    "inner": ("[[1, 2]]", {"AS01": "[[1]]"}),
    "rebind": ("[1]", {"AL01": "[3]"}),
    "detach": ("[3]\n[[1], 2]", {"AL01": "[3, 2]\n[3, 2]"}),
    "replace": ("[[3]]", {"AS01": "[[1]]", "AS02": "[[1]]"}),
    "chain": ("[[1, 2], 2]", {"AS01": "[[1]]", "AS02": "[[1, 2]]"}),
    "slice_outer": ("[1]", {"AL02": "[1, 2]"}),
    "slice_inner": ("[[1, 2]]", {"AL03": "[[1]]"}),
    "slice_chain": (
        "[[1, 2]]\n[[1, 2], 2]",
        {
            "AS01": "[[1]]\n[[1]]",
            "AS02": "[[1, 2]]\n[[1, 2]]",
            "AL02": "[[1, 2], 2]\n[[1, 2], 2]",
            "AL03": "[[1]]\n[[1, 2], 2]",
        },
    ),
    "slice_replace": ("[[1]]", {"AL02": "[[3]]"}),
    "append_value": ("None", {"MU01": "[1, 2]", "MU02": "[1, 2]"}),
    "append_state": ("[1, 2]\nNone", {"MU01": "[1, 2]\n[1, 2]", "MU02": "[1]\n[1, 2]"}),
    "append_alias": ("[1, 2]", {"MU02": "[1]"}),
    "plus_state": ("[1]", {"MU03": "[1, 3]"}),
    "plus_alias": (
        "[1]\n[1, 3, 2]",
        {"MU02": "[1]\n[1, 3]", "MU03": "[1, 3, 2]\n[1, 3, 2]"},
    ),
    "append_plus": (
        "[1]\nNone",
        {"MU01": "[1]\n[1, 3, 2]", "MU02": "[1]\n[1, 3, 2]", "MU03": "[1, 3, 2]\nNone"},
    ),
}


def response(family, rule):
    normal, overrides = ROWS[family]
    if rule == "MIXED":
        # Deep assignment copies and recursive slice copies. In the composed
        # slice-chain both copy boundaries insulate the original and slice.
        if family == "slice_chain":
            return "[[1]]\n[[1]]"
        return overrides.get("AS01", overrides.get("AL03", normal))
    if rule == "EQUIVALENT":
        # Only deviates on partial slices, which this closed pool never asks.
        return normal
    if rule == "UNKNOWN":
        return "Other output"  # Predicts that printing any list raises an error.
    return overrides.get(rule, normal)
