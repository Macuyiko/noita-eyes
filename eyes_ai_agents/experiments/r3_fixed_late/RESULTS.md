# Exact fixed-permutation witnesses for the two latest R3 openings

Both latest third-trigger prefixes from N1168 admit an arbitrary common
starting deck and a **single fixed trigger permutation**. The first case has
width 27, ordinary stride 39, and its third trigger at raw 23. The second
has width 37, stride 40, and its third trigger at raw 27. The width-27 branch
fails on raw 24, sharpening its third-trigger bound to raw 22 for a full
solution. The width-37 branch extends through raw 35.

The solver used the two proposed early trigger columns and labels, the
common-landing domain, and the third column. Which panels trigger at the
third column was free. No plaintext or isomorph equalities were supplied.
The two fresh physical controls passed before the search touched the Eyes.

| Case | Prefix fitted cells | Native search time | Solver branches | Additional cells across all nine panels with frozen key |
|---|---:|---:|---:|---:|
| Width-27 physical control | 207 | 2.12 s | 23,916 | 7 |
| Width-37 physical control | 243 | 3.01 s | 41,004 | 13 |
| Width-27 Eyes | 207 | 2.92 s | 119,737 | 8 |
| Width-37 Eyes | 243 | 3.28 s | 132,577 | 8 |

The two Eyes prefixes leave 26 and 17 ciphertext labels unseen. Any
permutation of these unused label names in the starting deck preserves the
fitted prefix with the very same trigger map, so the prefix has at least
26! and 17! starting decks respectively. Every continuation failed in at
most four attempted cells, counting the first illegal read. Neither
synthetic prefix witness recovered the true two permutations.

The exact model represents the position of an observed card in every frame
where it is needed and ties it to its ancestor frames through one shared
table. It recovers the head uniquely by locating the card in the current
deck. Positions are zero-based, header-inclusive, and the raw-0 symbol is
external. The full 1,036-symbol corpus was loaded, with historically exposed
target suffixes excluded from the prefix fits.

## Eight extra columns and the width-27 contradiction

The next test left trigger positions free from the third column onward,
carrying future observed cards through the ordinary rotation or the same
trigger map according to the head read. No previous key was supplied as a
hint. Both physical controls passed with the full eight additional columns.

| Case | Result through eight more columns | Native time | Start of search | Extra cells with frozen key |
|---|---|---:|---:|---:|
| Width-27 physical control | 279 fitted cells | 32.77 s | 8.30 s | 7 |
| Width-37 physical control | 315 fitted cells | 22.19 s | 8.42 s | 3 |
| Width-27 Eyes | Infeasible | 0.02 s | Closed in presolve | — |
| Width-37 Eyes | 315 fitted cells | 32.48 s | 9.36 s | 2 |

The width-27 contradiction already occurs on the first added cell column.
In the sole raw-23 branch, E1 and W2 both first trigger at raw 10, and
their decks therefore coincide immediately before raw 23. W2 reads 12 at
both raw 21 and raw 23. Because its first read is ordinary, two rotations
by 39 carry that card to head 6–31. It cannot be the head-zero trigger at
raw 23. In the same frame E1 reads 49 at raw 23, so 49 occupies some
readable head in 0–26. W2's ordinary rotation carries it to head 44–70,
yet W2 must read 49 at raw 24. This contradiction does not use the
entries of the trigger permutation. It also holds under the previous
common-landing relaxation. The independent certificate checks the arithmetic
and reproduces the contradiction with frame matchings for every allowed
landing 27–35.

The fitted width-37 key permits only one extra read each in W3 and E5.
It fails immediately at raw 36 in the other seven panels. Four labels
remain absent from its training window, giving at least 4! starting decks
by relabeling alone. Neither extended synthetic witness recovered its true
key or all its fitted plaintext heads. The test measures exact prefix
compatibility and retrospective continuation, without an identified
historical mechanism or plaintext.

The independent audit physically replayed all fitted keys and compared
both encodings against 86,400 miniature physical keys across ten fixtures.
Two invalid preliminary tail runs exposed a cohort-label shadowing bug and
a key-serialization error. Their code and logs are preserved in the
`invalid_*` folders. The corrected encoding passed the exhaustive controls
before its results were accepted. The run records and receipts pin the
source, case, model, witness and log hashes.

Reproduce `run.py`, `tail.py`, `audit.py`, `boundary.py` and `certificate.py`
with `uv run --no-project --with ortools==9.15.6755 python -B` from this
directory. The [prefix plan](PLAN.md), [eight-column plan](TAIL_PLAN.md)
and [boundary plan](BOUNDARY_PLAN.md) state the scopes. See the
[physical audit](audit.json) and [raw-24 certificate](certificate.json).
