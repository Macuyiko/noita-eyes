# Conditioning on the real 20-cell common opening still leaves 81 partners

**All 81 formerly allowed W4[68] labels have physical witnesses with a
single deck at raw 1.** Each witness produces the actual shared opening,
both private arms, the paired left passage, W4[67], and E5[66:99). It also
determines a complete hypothetical W4 right continuation; only the first
cell of that continuation is the forecast in this experiment. The W4
right values are not supplied to the solver. Training only on W4 and E5
does not require a common key to decode the other seven panels.

Reverse-time constraint: the common chart at raw 21 cannot be arbitrary.
Immediately after a nonzero read its card lies at slot 47..82 (subtract 37
from the emitting head modulo 83). After a trigger its card lies at slot
41. Thus, for a *known* chart the preceding head and previous deck are
uniquely determined on every legal reverse step. With partial bindings,
restrict the component domains and branch only when necessary. The solver
interleaves reverse opening reads with forward flank reads, and jointly
packs all private, opening, and continuation labels into one permutation.
The W4[68] value comes from physically applying the shared E5 head after
the extra W4 update.

| Eyes private histories among the 42,160 fork-compatible pairs | Count |
|---|---:|
| Common raw-1 deck physically replayed | 20,969 |
| Rejected in the two bounded passes by completed searches | 20,763 |
| Still undecided at the final node cap | 428 |

The 428 UNKNOWNs might increase the *history count*. They cannot enlarge
the first-label set: label 57 would require retaining the previous left
partner despite a derangement; 21 would be an immediate double. Every
other label, including the observed 8, has a concrete initial deck. The
global rename reproduces the margins and counts. The plant controls
retain true history and have different support breadths. A single
retained key per tape initially misses the true first label on plant 0;
targeting missing labels subsequently recovers it. Plant 0 has at least
31 of 81, plant 1 all 82 of 82 candidates under their respective simple
upper bounds. A failure to return a candidate is not a contradiction.

`opening_result.json` records an initial/fork deck for every witnessed
Eyes label before checking W4[68], and `score.json` hashes this frozen
file. `partners.json` is the separate, predeclared positive-only
follow-up; no additional label search was needed on Eyes. `check.py`
independently transports card *positions* instead of deck lists and
replays 560 primary per-label keys across the two stages and four cases.
Run `run.py`, `opening.py`, `partners.py` and `check.py` in this folder
with `uv run --no-project python -B`. Prior exposure is explicit: this
is retrospective evaluation. No plaintext, historical key or input tie
has been recovered. See [FORK_RESULTS.md](FORK_RESULTS.md) for the
earlier raw-21 scope.
