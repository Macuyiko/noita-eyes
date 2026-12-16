# Direct triple readout: compact numeric charts need at least81 input heads

For the DIRECT nine-card stable-extraction model and all4032 tested numeric
chart parameters, the Eyes force **at least81 distinct input-position triples**
in the synchronized training portions, with either first-symbol framing.
Thus every version with at most80 fixed input symbols is excluded within this
chart family, even allowing arbitrary different initial card orders per panel.
No repeated-plaintext/isomorph equality or language hypothesis is used.

Two fresh physical prefix-only fits recover compatible charts and predict
all420 reserved source ciphertext cells correctly from reserved source inputs.
This validates this finite chart-recovery method on those controls; it does
not recover an Eyes key, initial order, language or plaintext.

## Distinct model and synchronization inference

Unlike N718/N734/N789, there is NO moving84-tile board. State is a9card order.
Input selects three positions other than012; emit the label assigned to their
three card identities, then stably collect those cards at the front. The last
emitted set occupies012, so excluding that head prevents immediate doubles.
Prototype includes encrypt/decrypt/reverse.

This model permits84 ciphertext labels, although only83 occur in the analysis
corpus. The potential unseen label83 is an explicit model choice. No evidence
establishes that the historical alphabet has84symbols. All actual data remain
unchanged;84-label synthetic controls are separately stored fixtures.

Chart label c maps to lex/colex combination rank(a*c+b)mod84, with a a unit
mod84 and b0..83. There are2*24*84=4032 parameter triples, including residual
card-gauge duplicates; they are not independent cipher replications. Arbitrary
non-numeric output charts are outside this exclusion.

Stable collection sorts cards by output-membership histories, newest bit first.
Maintain an ordered partition of cards still having identical histories. Once
all classes are singletons, current card order is known regardless of its
initial order. Thereafter each observed output forces one input head. The
union of those heads across panels is a necessary alphabet-size lower bound.
This is a fixed position-selector model; state-dependent selection of different
heads for the same plaintext symbol would invalidate that alphabet implication.

Only post-synchronization input positions are counted. Across all actual
parameter/panel cases synchronization occurs after4..19 encrypted cells.
Every exact local cut is retained in each result record. Excluded raw input
ranges are[external:external+sync), with external0/1 explicitly named. The
entire1036-cell corpus is loaded; no silent shortened corpus is substituted.

## Frozen split and exhaustive result

Fit floor4L/5 encrypted prefixes per panel:826 training cells with raw0encrypted,
817 with raw0external,210 reserved cells in either framing. Every chart receives
the same complete training evaluation. Select the FIRST minimum support chart
in lex/colex,a,b order; freeze chart, observed input-head set and synchronized
end states before evaluating suffixes. No plaintext or supplied initial-order
hints are used in fitting.

| First-symbol framing | Minimum forced train heads | Minimizing parameter triples | First selected chart | Frozen suffix reads using untrained heads |
|---|---:|---:|---|---:|
|encrypted|81|2|lex,a73,b19|4|
|external|81|4|lex,a29,b78|7|

The81 value is an exact minimum of the registered training-only necessary
bound, not an exact minimum over all full histories/initial orders. Therefore
the general exclusion is K<=80. The4/7 suffix entries are occurrences for the
first frozen minimizer, not counts of distinct extra heads or proof that every
possible K81 fit fails. No alternate chart is chosen after reserve inspection.
No claim that the actual language needs81characters follows outside this model.

Without a head-count restriction, the83 permitted heads make any no-double
ciphertext sequence replayable under an arbitrary bijective chart. Exact
replay is therefore not an identification criterion for this construction.

## Predictive physical controls and independent audit

Fresh sources819000/1 use lex/colex affine charts, encrypted/external framing,
random initial card orders and37 random input heads. Both visit all84 CT labels
and all37 commands, with no optimizer/resampling. Prefix fitting finds minima37
with two gauge-related parameter ties per source. The first frozen fits predict
all210 reserved cells each from their source input commands, without a fitted
head renaming. Source1's colex generating chart is recovered through a lex
gauge equivalent. Initial transient card orders are not recovered or claimed
unique. This is not ciphertext prediction without supplied control inputs.

The producer runs256 seeded encode/decode/reverse words and32 card-renaming
gauge checks before fitting. Independent literal stable-sort codecs check all
source histories and inverses. The auditor additionally checks32 uniform CT
isomorphs between different initial states of a fixed chart.

Independent audit PASS,19.313s: reconstructs colex ranks via combinadic counts,
and uses integer binary history signatures (newest bit most significant), not
producer ordered partitions. It reproduces every support bitset, count,
synchronization boundary and selected frozen state for ALL4032 parameters
in both source and both actual fits.64small synchronization oracles check all
120initial five-card orders each, including the unsynchronized case. All source
keys, frozen hashes,420 predictions and actual suffix diagnostics match.

An initial auditor placed newest history bits least significant, incorrectly
sorting oldest-first, and failed its first exhaustive synchronization oracle.
Only the auditor bit ordering was corrected; check_initial.py is retained.
The producer, frozen keys, predictions, model and parameter selection were
unchanged and were not rerun or retuned. Corrected auditor exits0. Producer
elapsed24.953s, all scans complete below120s/dataset; no UNKNOWN exclusion.

All actual data/lengths were exposed previously. Reserve is frozen within this
experiment, not a blind historical holdout. Controls are physical semantic/
recovery tests, not target-matched null data or p-values. No cross-panel
transitions or English/Finnish scoring. Coordinates raw zero-based/header-
inclusive/half-open with encrypted-index sync boundaries explicitly converted.

Source parameter/initial-order/alphabet key hashes are in sources.json;
corpus/prototype/source/code hashes in result.json; audit pins result/checker.
Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Arbitrary triple charts, moving-blank models, larger fixed input alphabets and
state-dependent selectors remain open. No historical key or plaintext recovered.
