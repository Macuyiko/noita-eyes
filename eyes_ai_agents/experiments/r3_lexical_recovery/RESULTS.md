# R3 recovery from word constraints and opening cribs

The blind solver found no complete starting deck in either synthetic control
within budget. Giving it a few correct initial slot bindings made exact recovery
possible on both. The blind gate stayed closed and no key was fitted to the Eyes.

Both controls use a common arbitrary 83-card starting deck across nine panels,
with a known trigger permutation and stride, space at input zero, and ASCII
a–z at inputs 1–26. The training panels supply 795 body cells. The reserved W4
and E5 supply 232 body cells. The nine full panel lengths come from the pinned
corpus. Position zero is treated as external to the cipher in this experiment.
The solver uses a fixed 4,746-word lexicon and gets no target word shapes from
the fixture. See [the blind plan](PLAN.md) and [the crib plan](CRIB_PLAN.md).

| Synthetic trigger | Blind stop | Peak of 795 training cells | Successful E1 crib | Distinct pins | Exact reserve heads |
|---|---|---:|---|---:|---:|
| Arbitrary, stride 37 | 75 seconds, 54,946 nodes | 96 | 1 word plus separator | 7 | 232/232 |
| Mongean, stride 31 | 100,000 nodes, 40.59 seconds | 149 | 8 words with separators | 37 | 232/232 |

The anchored solver gets the slot bindings derived from the true opening,
without explicit separator flags or plaintext from any other panel. Its first
successful trial took 20,186 nodes for the arbitrary trigger and 131 nodes for
Mongean. The Mongean trials with one, two and four words reached 148, 183 and
229 training cells before the 30,000-node cap. Those caps leave the minimum
sufficient crib length unresolved. The cribs are privileged synthetic data.

The [independent audit receipt](audit.json) pins the run records and audit code.
The records include the input and implementation hashes and the synthetic
source tapes and starting decks. The audit checked 1,200 small candidate decks,
physically replayed 2,054 generated body cells, and verified the five crib
attempts, both full recovered decks and both reserved predictions.
