# Selected-card-only face flipping is excluded without plaintext ties

Seventy-five of the83 eye labels have no possible alternating partner in
the corpus. This holds with raw payload starting at0,1 or2 in each panel.
Therefore the83-symbol readout cannot consist of41 two-faced cards plus
one auxiliary symbol if each ordinary emission reads the current front
and flips exactly that selected card, with no other orientation changes.
This exclusion permits arbitrary card rearrangements, arbitrary unknown
face pairing, arbitrary per-panel initial order/orientation and arbitrary
input alphabet. It does not assume any isomorph is repeated plaintext.

It includes the explicit reversible recipe "read rank, emit its visible
face, flip that card, move it to the front." Its fixed-rank state updates
are permutations and guarantee isomorphism for repeated rank words.
Rearranging cards alone cannot repair the obstruction. Reading either face
by a separate input choice, flipping unselected cards, skipped/extra flips,
changing face labels, multiple auxiliary symbols or a different readout
are outside the stated physical model.

## Exact minimum for the broader fixed-cycle pool model

The all-pair scan also gives an exact result for fixed cyclic homophone
pools with arbitrary pool sizes and independently chosen per-panel starting
phases and orders, as in N119:

| Payload start | Compatible pairs | Isolated labels | Maximum disjoint pairs | Minimum pools |
| --- | ---: | ---: | ---: | ---: |
| raw0 | 5 | 75 | 3 | 80 |
| raw1 | 6 | 75 | 4 | 79 |
| raw2 | 6 | 75 | 4 | 79 |

For raw1/raw2, the entire compatibility graph has only these edges:
(0,27), (0,35), (15,70), (27,76), (53,76), (53,82).
For raw0, (27,76) is additionally rejected. These are allowed necessities,
not identified face pairs or plaintext mappings.

To share a fixed cyclic pool, every two labels must alternate after all
other labels are deleted from each panel. Three labels in a pool would
therefore form a compatibility triangle. The full graph is triangle-free,
so all pools must have size one or two. Minimizing pool count is exactly
maximizing disjoint compatible pairs. Exhausting the at-most64 edge subsets
finds the displayed matching, and the independent upper bound given by the
sum of floor(component_size/2) is attained. Pair cycles and singleton pools
then reproduce the actual full payloads with permitted per-panel phases.
This supplies both lower and upper bounds for the exact minimum.

The79/80 counts concern input-code classes under this fixed-cycle rule,
not the number of letters in a language. The attaining partitions are
compatibility constructions with no semantic interpretation. A second
homophonic layer or an advance rule triggered by other inputs is not covered.
The phase-relaxed construction is not a shared-initial-phase physical key.

## Relation to earlier work and calibration

N119 proved a cap30 exclusion by a greedy31-label incompatibility clique
and allowed arbitrary singleton pools. It did not test the41-pairs-plus-one
physical readout or establish these exact minima. The new scan was chosen
for that two-face mechanism, and the exact broader result follows from its
complete sparse graph; no larger greedy clique search was repeated.
Earlier N417/N418 marker tests were found in the ledger and were not rerun.

Six fresh full-shape physical move-to-front-and-flip plants preserve all
41 true face pairs in every framing. Independent decoding from the known
physical state reproduces every input, and reversing every move restores
the initial deck and all orientations. Source seeds, face labels, move
choices and marker positions are regenerated exactly. No unknown physical
key recovery is claimed: the method is a complete necessary pair test.

The producer projects each label pair. The independent standard-library
audit instead intersects the sets of symbols between consecutive occurrences
of each repeated label. It reproduces the entire compatibility graph for
actual and globally renamed data, then checks every rejected pair's raw
same-eye recurrence and missing-partner interval. It validates all2047 binary
streams of length0..10, triangle-freeness, matching bounds and complete
phase-relaxed pool replay. The global rename is an invariance check, not
a statistical negative or independent replication.

All1036 symbols are loaded from the sole data/corpus.json, and all83 labels
occur in each analyzed framing. Payload omissions are explicit starts;
all remaining full-panel cells are used, including previously inspected
suffixes. There is no holdout or prediction claim. Raw positions are
zero-based, header-inclusive and half-open for certificate intervals.
JSON receipts contain exact input/code/plan hashes and all witnesses.

Commands: run.py, pools.py and audit.py with standard-library uv Python.
No plaintext, language, historical mechanism, key or puzzle solution is
established. Under a paired-eye hypothesis, a viable alternative must change
more than the selected card's orientation or use a different face readout.
