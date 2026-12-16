# N864: classify arbitrary maximum no-double read sets

Model-conditional theorem, not a cipher fit. Generalize Naugam's read positions
to any fixed set R of41 positions on83 slots. Input selects one member, emits
its card, swaps with position+D, rotates rightS. Require universal absence of
adjacent equal outputs over every root/input word. No actual PT equalities.

Proposed deduction: with t=D+S, no-doubles iff R and R+t are disjoint. At
size41, the t-cycle has41 selected positions and circular gaps all2 except
one3. Affine position reindexing maps R to0..40 and t to41 (with reflection).
The update remains fixed-distance swap+rotation with transformed D,S. Thus
the existing contiguous-window maximum-K family already represents every
arbitrary41-position universally-no-double readout, up to position/input
renaming. It does NOT represent every smaller R. Give an explicit37-position
counterexample to extending the theorem to smaller alphabets.

Before running: prove gap/conjugacy argument in THEOREM.md. Falsifier is any
maximum independent set not normalized, any changed emitted output/full deck
under affine transport, or a supposedly maximal37 counterexample extendable
to41. Recovery check is exact source encryption/decryption transport, not
key search. Controls include invalid read sets producing an actual double.

Budget standard-library deterministic tiny/oracle enumeration only,30seconds
target/60seconds outer; no SAT or substantial parameter fitting. Exhaust all
maximum independent subsets for n3,5,7,11,13 and every nonzero t, all D/head
one-step physical transport. For83 cover all82t*83gap-start frames and eight
physical steps each, deterministic inputs/root; no selection or time extension.
This is proof validation, not statistical significance or independent replicate
count. All1036 sole actual corpus symbols loaded/hash checked, not fitted.
Everything previously exposed, no holdout, key/plaintext/language inference.

Tie scope to the retained N500 census, without rerunning its screen:74 maximum
K41 reflection classes per framing survive its necessary tests. Our four-case
matrix covers2 classes, not all74. Original N500 hashes must match. No prior
ledger theorem found for arbitrary maximum read-set affine normalization;
N500 used a contiguous window/reflection; N503 affine INITIAL KEYS is different.

Independent checker separately enumerates tiny sets in bitmask form and full
physical transitions, validates exact theorem witnesses/counterexample/hashes.
Append afterN863 without reserializing history, baseline verify. This does not
certify earlier native UNSAT or solve the Eyes.
