# Cancelling two-output macro cipher excluded by short fixed-map certificates

N829 tests a simpler paired-output subset derived from N828. One plaintext
symbol selects inputs[a,a+S mod83]; their swaps cancel, emitting two cards and
rotating the deck by2S. For D33/S8/K41 this offers33macro symbols; D37/S4/K41
offers37. This is NOT the general one-output-per-input Naugam mechanism.

Within any such message, each paired output must be(x,P(x)), where P is the
initial deck's fixed D-neighbour map. Pure rotations preserve P. The necessary
functional condition fails for EVERY panel in BOTH whole-message alignments,
even allowing a different arbitrary P for each panel. All512global alignment
choices also fail. No starting-deck search or plaintext assumptions are needed.

E1 alone supplies a complete two-alignment rejection:

| Pairing starts at | First pair | Conflicting pair |
|---|---|---|
|raw0|raw[30:32) = (21,19)|raw[38:40) = (21,70)|
|raw1|raw[7:9) = (29,24)|raw[21:23) = (29,13)|

The same first output cannot have two different fixed partners. Each of the
18local certificates has this outgoing form, so no injectivity or single-cycle
assumption is required for the actual rejection. The proof covers any fixed
nonzero D, rotation, read window or macro alphabet for this reset-pair scheme,
because the fixed-neighbour invariant is independent of those details. With83
cards and D!=0, P would in fact be one83-cycle. D0 emits equal adjacent pairs,
also incompatible with the corpus. Even separate per-message initial decks do
not save the tested framing/model.

Framing explicitly permits pairing from raw0 or raw1 independently per panel,
and at most one unmatched final cell. All remaining consecutive pairs are used;
every omitted boundary index is recorded. All1036 raw cells are loaded. No
interior deletions, phase changes, arbitrary extra headers or other crops are
tested. These are framing hypotheses, not silently changed analysis data.

Two fresh full physical sources829000/1 (33-/37-macro alphabets) match the raw
panel lengths and pass their correct alignments; each has exactly one globally
admissible alignment among512. Known keys/inputs are literally replayed. Every
completed macro is independently checked to preserve the entire deck up to2S
rotation. No coverage conditioning or source resampling.

A frozen lexicographic second-output swap in source0 preserves every panel's
length and full symbol counts, first-half positions, all other pairs and the
lack of adjacent doubles, while breaking the true partner function. It rejects
under both local alignments of the altered panel and all512global choices.
This is a semantic negative control, not a statistical null or p-value.

Producer0.213s; independent audit PASS,0.231s. Audit independently checks8465
partial functions on3/4/5labels against exhaustive one-cycle completions using
a different extension test, regenerates both source RNG streams, replays all
physical inputs and macro rotations, verifies the count-preserving mutation
and its frozen selection, all72local/2048global control+actual tests, and2092
literal certificates. The512phase combinations reuse local contradictions;
they are not independent replications. No native solver, timeouts, forecasts,
language identification or unknown-key recovery is involved.

Scope: excludes the whole-message TWO-output cancelling-macro/static-neighbour
interpretation under the stated boundary allowance. It does not exclude
occasional cancelling digraphs, general Naugam, arbitrary two-output codebooks
with nonfunctional pairing, longer cancelling blocks, variable internal
framing, or other state updates. N828's local resynchronization constructions
remain valid. No actual cipher/key/plaintext is established.

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All actual data exposed before this test. Coordinates raw zero-based,
header-inclusive, half-open; a paired edge at i means raw[i:i+2). Exact input,
source/key/code/mutation/result hashes in result.json/audit.json. Commands:

```text
uv.exe run --no-project python -B experiments/reset_pair_wheel/run.py
uv.exe run --no-project python -B experiments/reset_pair_wheel/check.py
```
