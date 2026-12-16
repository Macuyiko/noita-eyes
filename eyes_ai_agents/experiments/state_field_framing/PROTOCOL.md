# N175: visible initial-state framing, mechanics only

Frozen before enumeration. No language fitting, crib, letter map, unknown-key
search, suffix selection or claim that this framing was used by Noita.

Observation: actual full position1 is66 in all nine panels. Hypothesis: full
position0 is external metadata, position1 is an explicit initial-top state
field u=C[0] from one common arbitrary initial deck C, and full positions[2:n)
are plaintext-selected non-top-slot outputs followed by permanent top swaps.
The slot-to-letter map remains unknown. Metadata is retained and unused by
this hypothesized cipher. A common reset predicts the same state field.

Model-conditional reduction: start identity card/initial-slot labels and pivot
u; process full[2:] by ordinary fixed-pivot swaps. This is N173 on full[1:],
not on full[0:]. Arbitrary order is absorbed into the homophonic map F except
F[u], which is unused. No physical order or letter map is recovered.

For h=full[0] different from u, compare N174 with initial top u: an IV swap
emits h, then its first plaintext operation emits u. These two swaps restore
the initial physical deck. The removed first carrier is h; all subsequent
carriers must exactly equal the new state-field decode. If h=u the old IV
model cannot emit u as its next non-top output, while metadata/state framing
can contain two equal fields. Do not extend the equivalence to that case.

Falsifier: any mismatch between physical slot replay, normalized decode and
two-swap reduction in the finite universe or actual/control streams invalidates
the implementation or asserted scope. Fail rather than repair after evaluation.

Budget: all n=2..5 initial deck permutations, all metadata values h, and all
four-body-operation sequences of non-top physical slots:161668 framed records,
646672 true body cells. Inspect h=u separately as a non-equivalent framing edge.
For h!=u, independently replay N174 physical swaps and its base-carrier formula.
Use16 seed-fixed83-card arbitrary physical decks with actual panel lengths
for source mechanics, not unknown-key recovery or language calibration.

Input: sole data/corpus.json, all1036 cells. No fixture substitution. Original
full cut floor(2*n/3), state-field prefix full[2:cut)670, original suffix348,
whole plaintext-candidate body1018;9 metadata+9 state fields retained. New body
coordinate b=fullpos-2. No state reset at cut. Zero-based/header-inclusive/
half-open intervals otherwise. All actual data previously exposed.

Controls: inspect ALL16 existing N174 joint controls without selecting or
generating replacements. Require literal metadata/state fields, raw both-split
counts, state-frame carrier both-split counts, raw ANDcarrier N15 contexts,
within-panel equality and no doubles. Reused controls are not new independent
replications. Only assert compatibility for those which pass all checks.
No language ranks or pvalues. Derive why subtraction of the fixed first old
carrier h preserves these counts, then check independently with physical lists.

Recovery check: forward encoding from literal known physical slots and independent
inverse lookup must agree for every finite case and known-deck fixture. This is
mechanical roundtrip only, NOT unknown-key/plaintext recovery. No evaluation
split is used for fitting; original prefix/suffix are retained to verify the
future boundary and control invariants. Exact corpus, controls, mask, code and
artifact hashes required. Ledger afterward; baseline verifier before claims.
