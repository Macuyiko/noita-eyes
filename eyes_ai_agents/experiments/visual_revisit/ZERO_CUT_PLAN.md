# One literal zero-cut check, fixed before calculation

Hypothesis: the unique 000 in a panel marks its end, so read from the following
trigram around to 000 last. Use all nine full panels from data/corpus.json;
only the six panels containing 000 have a defined cut. Do not invent cuts for
the others, reorder panels, remove headers, or change the trigram convention.

Budget: one deterministic pass. Show cut positions and short contexts. For each
of the fifteen eligible panel pairs, count matching symbols immediately after
000 and immediately before 000, excluding the forced matching 000. Record
whether either match crosses an original panel boundary. Crossing would supply
a new literal juxtaposition; a run wholly inside the original panels only
repackages an already present match. Also report the unchanged-cut common
prefix for comparison. No key fitting or statistical ranking.

Falsifier for an immediate alignment payoff: no non-forced shared run crosses
an original boundary, and zero cutting does not reveal a shared opening across
the eligible panels. This does not falsify an end marker or circular cipher.

Controls: retain full sequences, expose original coordinates, and compare with
their unrotated forms. No shuffled null or significance claim; the six markers
and fifteen overlapping comparisons are not independent replications.
Recovery/sanity: hand-constructed rotated copies with a known zero cut must
recover their common cyclic order. Evaluation: descriptive, already-exposed
full corpus; no unseen split, forecast or plaintext inference. Input/code hashes
and zero-based header-inclusive coordinates go into the result.
