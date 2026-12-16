# N359: shared-shuffle XGAK cannot supply a universal no-double guarantee here

**E1[23] = W2[24] =49** is already a counterexample in the fitted-prefix region.
It refutes the conjunction of one shared shuffle, one common starting phase,
stationary available output heads, and prevention of doubles for EVERYinput
pair. It does not rule out a single-shuffle encoder whose observed no-double
property is accidental or achieved by restricting carrier choices.

The source-grounded candidate comes from the original XGAK definition retained
in N358: all input characters can share a position permutation and differ only
in their output heads. Here C(initial deck),P(shared permutation)andH(active
heads)are all unknown. No language, alphabet-size cap, literal numeric order,
plaintext alignment, initial top or specific cycle structure is supplied.

In the read-before convention, the possible output set at time t is

    V_t = C(P^t(H)).

For automatic no-doubles for every pair of head choices, H and P(H)must be
disjoint. A bijection preserves disjointness, so V_t and V_(t+1)must be disjoint
at every time. Consequently the same value cannot appear at time t in one
panel and time t+1 in another panel starting at the same phase. Read-after
with the same shared update has the equivalent transported head set.

Our explicit source pair violates that invariant. There are52such cross-panel
matches in raw[0:floor(2*n/3)) and the same52in raw[1:floor(2*n/3)); all52are
interior, so discarding the first cell does not remove this contradiction if
the bodies reset to a common phase. These are overlapping descriptive matches,
not52independent confirmations, and the two framings are not independent tests.
Only one exact pair is needed for the proof.

This is broader in cycle structure than N155's single83-cycle/linear-step
scope. It uses cross-panel neighboring columns rather than within-panel
lags82/84, and needs no alphabet cap or search over83!permutations. N155's
within-panel prefix result remains unchanged; this is not a rewrite of its
old scope or evidence. Header-driven panel offsets, differing initial states,
variable updates/head availability, and output-controlled carriers are outside
the present common-phase/hard-guarantee model.

The distinction between observed and universal no-doubles is essential. A
stored toy uses C=[0,1,2], P=[1,2,0], H={0,1}. Two head words[0,0]and[1,1]
produce[0,1]and[1,2]. Neither observed message has adjacent equal symbols, but
the cross-panel neighbor equality is present. This is a valid shared-Pencoder
for those messages; its head set does not guarantee no-doubles for all choices.
It demonstrates why the actual no-double observation alone is insufficient
to exclude the whole shared-update family.

Calibration before the actual scan:

- All50360permutation/head-subset cases for deck sizes2..6agree between direct
  all-head-pair output tests and support disjointness.
- Six fresh full-nine-shape keys,37heads each, two each of cycle types[83],
  [2,4,7,29,41]and[3,4x20]. Their head supports are independent sets meeting
  every cycle. No output-coverage or no-double rejection/filtering was used.
  All fixture prefix scans satisfy the invariant under both framings.
- The independent checker uses adjacent column SETS instead of producer
  panel-pair loops, validates every match/raw span, rebuilds the tiny tests
  through inverse permutations, and replays all6216fixture outputs using
  inverse positions. PASS. This is supplied-key mechanics, not unknown-key
  or natural-language recovery.

A global full-corpus label permutation transports all52matches exactly in
both framings. This is invariance, not a negative/null/p-value or independent
replication. No fitting/selection budget differs between actual and transport.

The sole analysis corpus remains all1036symbols. Actual comparisons use only
raw[h:floor(2*n/3)),h0or1; no full/suffix expansion followed the result. All
target data were preexposed. No actual key, source text, alphabet, language,
plaintext edit alignment, forecast, GAK/XGAKidentification or puzzle solution
is claimed. The result is a conditional necessary-model exclusion, not proof
that the historical cipher must use two updates or must use S83.

Canonical coordinates are zero-based, header-inclusive, half-open. The source
pair spans E1[23:24)andW2[24:25). In h1body-relative indexing these would be
22and23; the stored result consistently uses canonical raw positions.

Result SHA256:
189825d0faccdf78cf40b6ea78edab062935b9bf422fb729c8ec03827ce6c1a7.
Checker SHA256:
e044e1491ac9d23497f6013d39fef92e88da75ababefcd99643e0629a0c6b266.
Exact corpus/source-receipt/code/plan/fresh-key hashes, all source matches,
transport and the outside-scope counterexample are retained in result.json.

Commands:

    uv run --no-project python -X utf8 -B experiments/shared_update_boundary/run.py
    uv run --no-project python -X utf8 -B experiments/shared_update_boundary/check.py
    uv run --no-project python -X utf8 -B verify.py
