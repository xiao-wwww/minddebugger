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

Run the pairwise witness check and hand-derived fixtures with `python -m unittest discover -s backend/tests`. Integer variation within a family counts once. Mixed rules may be indistinguishable from one supported rule. Function arguments, scope and the mutability module remain outside this slice.
