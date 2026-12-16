# Individual repeat constraints on a fixed clock

A single 83-cycle with one common reset and at most 64
read heads cannot explain H2 or H3 as mostly equal-code
passages. Either window requires at least **three unequal
code pairs** in that model. Each window was tested on its
own, in both reset framings, allowing every possible one-
or two-pair disagreement. No jointly imposed isomorphs
or plaintext were used.

| Window | Aligned raw intervals | Symbol pairs | Unique required-edge sets per reset | Cap-64 fits |
| --- | --- | ---: | ---: | ---: |
| H2 | E4 `[57:90)` / E5 `[58:91)` | 33 | 382 | 0 |
| H3 | E4 `[68:102)` / W4 `[71:105)` | 34 | 237 | 0 |

The counts include all one- and two-cell omission patterns
after deduplicating repeated edge constraints. All 1,238
queries exhausted. The corresponding exact-window tests
also exhausted. The complete target corpus constrains
the total head count in each query, not just the windows.
No target witness was found under these hypotheses.

## What the isolated repeats force

If two matched readouts use the same head, and their times
differ by d, the second ciphertext label is the first
advanced by d positions in its clock orbit. Connected
labels therefore have fixed relative positions modulo
the orbit length. On any proposed orbit, their occurrence
times force a set of read heads. Translating two of these
label groups into the same orbit must preserve both their
internal spacing and disjoint deck positions.

Using just individual and paired groups, the full-window
H2 hypothesis gives a 57-head single-cycle lower bound.
H3 yields 60. H1 and H5 leave the previous bound of 53.
Permitting even one strategically placed omission drops
these particular bounds back to 53. The exact full search
shows the excluded 64-head ceiling is much more robust.

Allowing arbitrary cycle inventories leaves the coarse
group bounds too weak to exclude 37 heads across all
topologies. Those bounds let unassigned labels use
optimistic orbit placements. The independent no-plaintext
short-orbit exclusions in N1230 retain their separate
scope. The present 64-head results are for one full
cycle with a common reset and one fixed read head per code.
They do not decide which Eyes plaintext matches are real.

## Verification

All 1,036 input cells were already exposed. The raw-1
framing omits each panel's first cell. Window coordinates
are zero-based, header-inclusive and half-open.
Sixty-five physical controls checked the group bounds.
The completion code agrees with 65 tiny permutation
oracles and replays a full 37-head physical fixture.
An independent search reproduces all four exact-window
exclusions using only six of the translated groups.
It also reproduces the largest native omission search in
each window and framing using at most ten groups.
The audit checks all omission sets, results and serialized
input hashes. There is no language or key recovery claim.

```text
uv run --no-project python -B experiments/clock_repeat_orbits/probe.py
uv run --no-project python -B experiments/clock_repeat_orbits/lift.py
uv run --no-project python -B experiments/clock_repeat_orbits/omit.py
uv run --no-project python -B experiments/clock_repeat_orbits/audit.py
```
