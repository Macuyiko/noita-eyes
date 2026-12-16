# Twenty frozen initial positions already force the W1 extension failure

N838 produces a **verified forbidden partial initial deck**, rather than another
solver timeout. Under Naugam83/D33/rightS8/K41, no complete initial deck with
the20 positions in forbidden_root_clause.json can reproduce W1 raw[1:52).
The other63 cards are entirely free, including their initial positions.
No reset, E1 alignment or isomorphic plaintext-equality hypothesis is needed
for this rejection. It is conditional on those20 particular position bindings,
not an exclusion of Naugam or a recovered historical key.

These bindings come from N834's frozen local witness. Its joint fitted region
contains38 labels, while W1 raw[1:52) uses only32, all already among those38.
Keeping those32 positions fixed makes its failure independent of how the other
51 labels fill the deck. A deterministic greedy relaxation reduces the
certificate to20 bindings, allowing the other63 positions/cards to change.

## What the finite certificate shows

Track just the20 marked card identities and their positions. For a marked
output, its position forces the read head. For an unmarked output, allow any
head0..40 not occupied by a marked card; deliberately forget which unmarked
identity was emitted or whether it repeats later. Apply the exact swap and
rotation to marked cards. This is a relaxation of every full physical deck.

Every genuine full-deck execution projects to one of these paths: its marked
outputs use their actual positions, its unmarked outputs never emit a marked
card, and the marked positions evolve by the same physical swap. Therefore an
empty projected-state set proves that no full deck extending the marked root
assignments can produce the ciphertext. A nonempty projection is not a key.

Independent exhaustive propagation yields27536 possible marked-position states
after W1 raw[1:51), before the next output at raw51. In every one of them the
required card26 is at **head45 or78**, both outside0..40. The next layer is empty.
All earlier layers are nonempty. Thus this failure survives every assignment of
the63 unmarked cards. Positive prefix raw[1:51) remains physically valid at the
original N834 key, and the independent projection agrees with native counts.

The reusable exact clause is:

```text
at least one of these initial positions must differ:
13:35, 14:65, 19:11, 21:70, 25:82, 26:10, 29:44,
30:27, 32:1, 42:77, 48:55, 49:81, 52:23, 54:76,
61:52, 62:2, 66:22, 70:19, 75:43, 81:3
```

Notation card:slot refers to the initial deck before the first payload symbol,
with raw first symbol external. The same impossibility applies to smaller read
windows K<=41 by monotonicity, keeping D/S and the20 bindings fixed. No wider
alphabet/read-window conclusion follows.

## Budget, controls and limits

One pass over32 initial labels, sorted increasing frequency then label ID.
Each candidate has100000 states/layer and3s native wall caps, no retries:
12 complete UNSAT deletions,2 projected SAT,18 state-cap UNKNOWN. All deletions
are accepted only on complete empty-layer proofs. Final set has20 bindings;
**neither minimum cardinality nor inclusion minimality is claimed**. No time
cap fired. Native deletion calls total about0.77s on this machine. The native
implementation groups equivalent untouched-head transitions; its hash table
uses full byte comparisons, not hash equality alone.

Sixty tiny p5/p7 cases compare complete native layers against explicit Python
head enumeration. All33649 consistent full-key completions are independently
enumerated to verify that projected UNSAT never rejects a genuine full key.
Projected SAT can have no full physical completion, as expected from the
deliberate forgetting of unmarked identity. Four frozen global label-renaming
controls preserve the final state counts; these are invariance checks, not
independent null replications or statistical significance.

The independent checker re-enumerates every final actual state using all legal
heads, with no native DLL or compressed successor generator. It matches all52
layer counts, certifies the final empty layer, and records SHA256 hashes of each
sorted state set in independent_layers.json. Because the final forbidden set
is a subset of every successfully deleted candidate, its independent proof
also validates those earlier successful rejections by monotonicity. It does not
independently recompute all18 capped candidate searches or assert that their
UNKNOWN outcomes are necessary. The chosen final certificate remains exact.

The frozen key is unchanged, compact sorted-JSON SHA256:
c8110be846c046e082b6a1a77ffc59eb108939c3c4fac220969126cd977de8c7.
All actual failure data were exposed before selecting this certificate; no
blind forecast, language, plaintext or new full-corpus compatibility is claimed.
This gives a sound reusable root constraint; it is not a demonstrated full-key
recovery method. Although63! full deck completions are excluded, this particular
root conjunction represents only about5.025e-38 of the unconstrained83! decks.
The large absolute count must not be mistaken for broad keyspace pruning or
posterior entropy. Other ciphertext constraints are not included in that ratio.

The sole actual corpus is loaded in full1036 cells; this explicit proof uses
W1 raw[1:52), zero-based/header-inclusive/half-open, external index=raw-1.
Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Input/frozen-key/C/Python/DLL hashes are in result.json/audit.json. Native DLL
built with Zig0.16.0:

```text
zig cc -O3 -shared -o experiments/naugam_partial_key_nogood/project.dll experiments/naugam_partial_key_nogood/project.c
uv.exe run --no-project python -B experiments/naugam_partial_key_nogood/run.py
uv.exe run --no-project python -B experiments/naugam_partial_key_nogood/check.py
```
