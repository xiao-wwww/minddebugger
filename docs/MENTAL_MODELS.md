# Assignment and aliasing registry v1

All six candidates interpret the same ordered statement tuples. The domain is bounded lists of integers and nested lists, three local names, one module frame, and full slices. H00 uses CPython as its admission oracle. Each other candidate changes one operation.

| ID | Operation and deviation | Witness family | Correct repair fact |
|---|---|---|---|
| H00 | All supported operations follow Python | All families | Assignment binds a name to the evaluated object. |
| AS01 | Explicit name-to-name assignment recursively copies a list | inner | Assignment preserves object identity and nested references. |
| AS02 | Explicit name-to-name assignment copies only the outer list | outer | The outer list remains shared too. |
| AL01 | A name assignment merges both same-frame link groups. Every later binding to a member propagates to the group until frame exit. Mutation changes the shared object. | rebind | Rebinding changes only the target name. |
| AL02 | A full slice returns the original list | slice_outer | A full slice creates a new outer list. |
| AL03 | A full slice duplicates the whole nested structure | slice_inner | Nested objects remain shared. |

Run the pairwise witness check and hand-derived fixtures with `python -m unittest discover -s backend/tests`. Integer variation within a family counts once. Mixed rules may be indistinguishable from one supported rule. The list mutation extension below has its own candidate set. Function arguments and scope remain outside this release.

## List mutation extension

The second candidate scope contains H00, MU01, MU02 and MU03. MU01 returns the modified list from append. MU02 returns an appended copy while leaving the receiver untouched, including when the return value is discarded. MU03 mutates and returns the left list in a list addition. Each candidate follows baseline semantics for its unaffected operations. Explicit concatenation is limited to a list plus a singleton list. The six diagnostic and four transfer families in this scope include independent checks of return values and original receiver state. Integer cells (MU04), functions and scope are deferred.

[Complete pairwise witness matrix](evidence/witnesses.json). A scope is fixed for the attempt. When the scope fails to fit, the system can abstain. Cross-scope replay requires shared evaluable evidence and is unavailable in this release.
