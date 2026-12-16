# Naugam has exact short resynchronizations, but literal agreement is not deck equality

N828 gives a construction identity and complete local state-collision tables,
not a recovered cipher/key/plaintext. Fix p83,D33,S8,K41 and a COMMON arbitrary
entry deck. Let R mean right rotation by8 and T_i the update after input head i.

For every a=0..32:

```text
T_(a+8) T_a = R^2
```

Both swaps act on the same edge in the co-rotating frame and cancel. Thus33
different two-symbol inputs share exactly one state update, independently of
the starting key. On the identity deck, input heads[0,8] emit[0,33] and[1,9]
emit[1,34], yet both leave the identical deck rotated right16. Input-head
indices are not recovered letters. This supplies a concrete source of exact
resynchronization without individual input generators being mutual inverses.
It does not establish that Noita uses the construction or these inputs.

## Complete short-word classification

All input words of lengths2,3,4 are grouped by their EXACT resulting slot
permutation. Every ordered pair in a group is classified by the joint repetition
pattern of its two ciphertext words. Arbitrary initial keys are exactly global
renamings of the identity deck; therefore a supported pattern has a local
entry-deck witness, while an absent pattern cannot coalesce from ANY common
entry deck for that length. This does not require enumerating83! initial keys.

| Length | All input words | Distinct updates | Ordered equal-update pairs | Joint output patterns |
|---|---:|---:|---:|---:|
|2|1681|1121|3793|3|
|3|68921|25901|491305|23|
|4|2825761|548389|72586721|295|

For length2 the class-size distribution is592singletons,528doubletons and one
33-word class. The doubletons arise from commuting disjoint swaps:
[a,c+8] and[c,a+8], a<c in0..32. The three joint ciphertext pattern types are:

- XY versus XY: same inputs, possibly a cancelling digraph or another update.
- XY versus YX: different inputs, commuting swaps, not pure rotation.
- XY versus ZW, all four symbols distinct: cancelling digraphs, pure R^2.

Three-distinct-symbol cases such as XZ versus YZ cannot coalesce in2steps.
Odd-length3 has no pure-rotation update because3transpositions have odd parity
and R^3 is even. At length4 there are98pure-rotation-compatible patterns and
268nonrotation-compatible patterns; these overlap. The largest update class
has2241words, all pure R^4. Uniform-input combinatorial counts are not a
probability model for unknown natural plaintext.

Producer uses the co-rotating frame and an exact16-byte sparse permutation
signature: four swaps move at most8slots. No probabilistic hashes group states.
A separate C implementation physically swaps/rotates full83-card decks and groups
by full83-byte final arrays; it independently canonicalizes joint outputs.
Complete pattern bitsets and all class-size histograms agree for every length.
Full producer0.000/0.013/0.987s; full independent0.001/0.054/3.676s for lengths
2/3/4. Entire producer/preflight/query run5.757s.120s per-enumeration guards are
unused. Sequential code finishes the exact finite enumeration; this is not a
single-worker full-key SAT timeout.

## Frozen actual queries and conditional findings

All36panel pairs are queried at their FIRST mismatch after a common ciphertext
prefix, lengths2,3,4, both raw0 framings:216records. Following literal agreement
is recorded, not used to select keys or infer full-state equality.

| First cell treatment | Length | Locally coalescence-compatible pairs /36 |
|---|---:|---:|
|included|2|0|
|included|3|0|
|included|4|18|
|external|2|35|
|external|3|1|
|external|4|33|

These counts are not probabilities or independent replications.87supported
queries have complete arbitrary ENTRY decks and input-head witnesses, physically
replayed for identical final decks. Those decks are not global keys: no preceding
prefix, other message, language or future prediction is fitted.

With the first cell external, E1/W1 first diverge over raw[25:29):
[80,82,40,63] versus[29,11,30,52]. Exact coalescence is possible, but ANY such
coalescence must be pure R^4, i.e. both blocks' swaps cancel. It is not enough to
infer coalescence merely because raw[29:33) matches.

The first-three-message group gives a useful joint restriction at the SAME
entry and endpoint: E1/E2 coalescence over raw[25:29) is also individually
possible/pure R^4, but W1/E2 coalescence is impossible. Thus E1/W1 and E1/E2
cannot BOTH merge by29 from that common entry: full deck equality is transitive.
Individually supported witnesses cannot be combined as one global explanation.
No merge is asserted to actually occur.

A transparently supplementary query, selected AFTER the216primary results,
checks the previously discussed second E1/W1 divergence raw[33:37):
[40,51,65,26] versus[25,26,54,20]. It too locally permits only pure R^4 coalescence.
Its separate entry-deck witness is saved. This does not prove one deck realizes
both divergences plus their common bridge. Common entry at33 would follow if
the first divergence truly coalesced at29. The supplementary query is not an
extra preregistered replication or a change to the library/model.

## Why a matching ciphertext suffix cannot erase deck differences

For fixed ciphertext card c and post-step deck, undo the right rotation. Locate
c at j, set h=j-D mod83, check h<K, and swap h/j back. This recovers the UNIQUE
previous deck and input head. Hence the ciphertext-driven transition F_c is
injective on valid states. Any fixed common ciphertext suffix is also injective:
two different decks cannot become identical halfway through such a suffix.

For these nonzero D/odd83 parameters, different first input heads also give
different post-step decks (their swapped edges differ). Therefore, if two
messages begin with different encoded headers and then share a literal run,
their decks cannot fully coalesce anywhere INSIDE that unchanged run. The
agreement can reflect still-different states. This is a property of this
specific mechanism, not all GAK/XGAK or all notions of reversibility.

This theorem clarifies the E1/W1 raw[37:50) thirteen-cell common run: if entry
decks differ at37, identical subsequent ciphertext cannot gradually erase the
difference. Full coalescence, if it occurs, must already have happened at the
run's beginning (or after another unequal ciphertext stretch). Literal
"resynchronization" and equality of the hidden full state are distinct claims.

## Validation and scope

Independent audit PASS,6.816s: both COMPLETE native classifications/bitsets/
histograms,18tiny native libraries versus independent Python literal grouping,
4358restricted-growth pattern-code cases,714library witnesses on identity and
randomly renamed decks, all216coordinates/support flags,87actual local witnesses,
supplementary witness, three-message incompatibility, and15360full small-deck
single-step inversions/injectivity checks. All original library inputs/code and
corpus hashes agree. No native target search is incomplete or treated as absence.

All actual data/first split locations were exposed; parameters and primary
selection rule frozen in PLAN.md before enumeration. No PT equalities, language,
initial numeric key, unknown-key recovery, forecast, p-value or cipher exclusion.
Source/input-head witnesses, exact bitsets, code/DLL/compiler/actual-input/key
hashes are in result.json/audit.json/build.json. The common-entry premise is a
model/hypothesis, not inferred from visible suffix agreement.

Sole actual corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates zero-based/header-inclusive/half-open; payload raw-external.
Commands:

```text
uv.exe run --no-project python -B experiments/naugam_short_resync/run.py
uv.exe run --no-project python -B experiments/naugam_short_resync/check.py
```
