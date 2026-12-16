# Generic injective14-card pair generators overproduce the observed carrier

N841: **none of2304 frozen generated corpora emits83 or fewer distinct pairs**.
This is a generative mismatch for the tested models, not a mathematical
exclusion of an injective91-output cipher or a probability for Noita.

| Distinct emitted pairs | Generated corpora |
|---|---:|
|91|2259|
|90|44|
|87|1|
|83 or fewer|0|

The actual external-first payload has1027 cells,83 distinct symbols, lag1..4
counts(0,5,9,26), and mean34-window IC0.01165482382243059. Exact IC numerator
sum9546 over730 within-panel windows, each denominator34*33=1122. All1036
actual cells are loaded; the first raw cell of each panel is explicitly external
for this model, not silently truncated. The full-frame metrics are also saved.

## Frozen construction and controls

Fourteen cards, pivot0,37 distinct input selectors from the78 nonpivot pairs.
Emit an injective label for the two cards and apply that input's fixed3-cycle.
Each full source decrypts with the supplied key. Both canonical lower-head-first
and independently fixed per-input orientations are tested. An arbitrary
injective output-chart renaming cannot alter these occupancy/equality metrics.
Initial deck is identity without loss for them; four random initial-deck
permutations independently confirm the invariance on a fixed case.

Three selector-graph generators: a full12-edge star plus25 random edges; a
random spanning path plus25 random edges; and37 uniformly sampled edges. The
selector order is shuffled independently of symbol-frequency rank.64 fixed
seeds each give192 graphs, reused across the two orientations, three frequency
regimes and two PT contexts. The2304 corpora are **paired and dependent**;
they are not2304 independent keys or trials. All happen to cover all14 active
positions. Ineligible uniform draws would have been retained and labeled,
not replaced; no redraw or coverage repair occurs.

Every source matches the actual initial ciphertext-prefix topology, with
distinct input symbols on sibling branches. Context0 imposes no further PT
equalities. Context1 adds the four explicitly hypothetical repeated input words:
raw E2[40:71)=[75:106), E4[58:90)=E5[59:91), E4[69:102)=W4[72:105),
E1[34:50)=W1[34:50). These are not established plaintext observations.
There are918/806 input classes respectively. Known-key input equality and
resulting ciphertext repetition-pattern matches are verified for every tied
source. Internal target CT patterns and literal post-divergence resyncs are
not imposed as PT or full-state identities.

Input symbols are drawn once per class with weights renormalized over legal
siblings: uniform; integer harmonic max(1,round(1000/(i+1))); and one dominant
weight36 followed by36 weights1. These are class-level generators conditioned
on the preserved equalities, not independent natural-language characters.
They do not claim to model any known Noita plaintext.

## Frequency and return profile

| Class-symbol weight regime | Distinct-pair range | MeanIC34 range |
|---|---|---|
|Uniform|90..91|0.00882..0.01380|
|Harmonic|87..91|0.00981..0.01956|
|Dominant36/1|90..91|0.01647..0.03041|

Uniform and harmonic samples include local IC values near the actual value,
but still overproduce distinct output pairs. The single87-pair case has mean
IC0.0194417991 and lag counts(0,45,36,26), unlike actual(0,5,9,26). It is the
posthoc descriptive minimum within the fixed budget, not a newly fitted model
or a universal diversity/IC tradeoff theorem.

All sources have no adjacent identical ciphertext, as follows from moving one
selected card to the unavailable pivot. The predeclared carrier screen
distinct<=83 has no passes. Consequently the more generous joint screen
(also IC<=actual+0.002 and lag2/3/4<=actual+(3,3,6)) has no passes either.
Those exploratory thresholds are not significance tests; there is no binomial
p-value or confidence claim. Overlapping34-windows are measurements, not
independent replications. No successful-seed extension or parameter optimization
followed the result.

This gives a concrete carrier-occupancy obstacle for these generic sources.
It does not rule out a specially structured selector key or input message
that suppresses eight pairs. The actual full output alphabet remains unknown.
No cipher key, chart, language, plaintext meaning or historical construction
has been recovered. A blind pair-chart search is not supported by a matching
generative profile from this test.

## Independent verification and provenance

Audit PASS: all2304 cases, every input/key/output hash and all192 key draws,
exact symbol draws, both independently reconstructed PT topologies and every
source's prefix/word constraints. Inverse card positions independently encode
and decode2366208 cells in each direction. All metrics are recomputed using
equal-position-pair counts weighted by the number of windows containing each
pair, rather than the producer's sliding counter. Another72 frozen cases use
direct Counter recomputation in every34-window. Four actual label renamings
and four initial-deck renamings preserve all metrics. These invariances are
not null replications. Per-cell budgets are uniformly64keys; none is selected
by whether it resembles the target.

cases.json.gz contains every class assignment, seed, input/output/key hashes,
metrics and screen decisions; keys.json/topologies.json allow complete replay.
The compressed artifact uses fixed gzip mtime0. No source plaintext/corpus is
silently substituted for the actual analysis input. All target/source topology
was exposed before this descriptive test; no held-out prediction, unknown-key
recovery or general family exclusion is claimed.

Sole actual corpus data/corpus.json SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open; external payload=raw-1.
Code/input/artifact hashes are in result.json/audit.json.

```text
uv.exe run --no-project python -B experiments/pair91_generative_profile/run.py
uv.exe run --no-project python -B experiments/pair91_generative_profile/check.py
```
