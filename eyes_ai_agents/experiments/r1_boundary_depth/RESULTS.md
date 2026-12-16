# Deeper boundary tests with shared slot phases

Eleven of the 24 previously unresolved full-panel cases are
excluded. Nine failed by the sixth or eighth separator. The
two cases with finished eight-separator searches and a surviving
history each failed over the full panels. The cumulative
consecutive-alias short-rotation grid now has 19 excluded cases
and 13 unresolved cases. There is no full target witness.

| Required separators | Cases tested | Histories eliminated | Compatible histories | Capped histories | Unrun histories |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 24 | 1,470 | 566 | 0 | 0 |
| 4 | 24 | 343 | 199 | 1 | 23 |
| 6 | 23 | 113 | 29 | 8 | 45 |
| 8 | 8 | 5 | 2 | 4 | 6 |
| Full panels | 2 | 2 | 0 | 0 | 0 |

The signed pairs give the even and odd word-length steps in
`new[i] = old[(i+s) % 83]`.

| Reset | Excluded by six boundaries | Excluded by eight | Excluded by whole panels |
| --- | --- | --- | --- |
| Raw 0 | `(-1,-2)`, `(-1,-1)`, `(-1,+2)` | `(-2,-1)` | |
| Raw 1 | `(-2,-1)`, `(-1,-2)`, `(-1,+2)`, `(+1,+1)` | `(+1,+2)` | `(-2,+1)`, `(+2,+1)` |

The N1220 search tracked the ordinary phase evidence for a
label at one rotation. This search also checks that when two
labels move through the same physical slot, they admit the same
ordinary pool size and phase. It enforces this only for cards
whose root positions have been fixed. It still relaxes the
partition into actual ordinary pools and uses no plaintext
alignments or language assumptions. Exhaustion of that relaxed
search also excludes the exact model for the stated case.

All 1,036 ciphertext cells had already been inspected. Every
search uses the full input panels for its reset framing, scanning
through the requested boundary or to the end if there are fewer
boundaries. Saved position indices are local to the framing.
Add the reset offset for the zero-based, header-inclusive
coordinates used by the repository.

Both generating first histories survived in the two physical
controls at every depth. The full searches recovered every true
separator in both controls under the same budget. Both returned
complete deck permutations differed from the generating decks. The
independent replay checked 796 target partial witnesses,
including the fixed-slot constraints. For 113 of the returned
deck completions, the cross-rotation phase check also holds
for every ordinary slot used in the observed prefix. That
test still relaxes the actual homophone grouping and no witness
survived a full target test. The audit repeats a six-boundary
exclusion for each framing and both new full-panel exclusions.

Reproduce in order from the repository root.

```text
uv run --no-project --with numba==0.68.1 python -B experiments/r1_boundary_depth/run_depth.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_boundary_depth/deeper.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_boundary_depth/deep_full.py
uv run --no-project python -B experiments/r1_boundary_depth/audit_depth.py
```

The JSON receipts include the complete inputs' hashes, stages,
fixtures, outcomes and timing. Timed caps may move between
histories on a rerun.
