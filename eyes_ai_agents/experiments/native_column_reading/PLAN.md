# Fixed physical-column reading plus static homophony

Native format N283establishes26trigrams per glyph row-pair. Hypothesis: read
trigram columns downwards, columns left-to-right, rather than canonical row-
pair order. Keep every first cell ordinary: all1036tokens. Order indices are
26*r+c for c0..25 then r0..ceil(n/26)-1, retaining only indices<n. Ragged last
row contributes actual cells only, no padding. This is a reading hypothesis,
not a claim that the renderer or designer intended it. No alternate width,
orientation, snake, mirror, header or column-key optimization.

After this ONE route, fit a shared83token->character static map, homophones
allowed, using existing EN63/FI69case-sensitive uppercase/lowercase/digit/space
models and unchanged annealer. No crib, plaintext alignment, source assignment,
hidden group or established alphabet size/language. Punctuation becomes space
only in these frozen scoring profiles, not in the corpus.

Budget:8fits total, four fresh known-key plants and, if all four pass, two
actual and two controls. Each fit8starts x250000proposals/same existing600s
between-start guard. Highest decoded-prefix firstfloor(2n/3) objective selects
map;348decoded-suffix cells evaluate frozen map. Source first70percent builds
model, fresh source carriers from last20percent at31000/34000offsets. Sources
are repeatedly exposed known books, not blind literary provenance. New random
keys, no resampling; ALL four plants must recover>=90percent suffix BEFORE ANY
actual/control fit. Failure means method-limit/unrun target, no rescue retry.

Plants encode source passages into fixed routed order. Allocate83carrier slots
by character frequency, requiring two for any character adjacent to itself in
the inverse-routed raw plaintext. Assign raw symbols in raw order excluding
previous raw carrier, then apply route for inference. This preserves no raw
doubles without filtering source passages or initial-key searches. Random
source encryption is a mechanics/recovery check, not a Noita construction clue.

One control uses one fixed326100-seed shuffle of the26columns, common to all
panels. It preserves each complete vertical column string, all per-panel
symbol counts, and copies INTERNAL to corresponding column strings across
panels. It changes joins between columns; it does not preserve all canonical
horizontal windows, nor train/suffix counts in the routed coordinates. Same
fit/selection budget. One control is not a p-value or significance distribution.
This preserves the column structure that could explain a score advantage.

Before fit: route/inverse all lengths1..157, and raw no-double/source/map checks
for all four plants. Every cell has a raw-index map; decoded route coordinates
separately named0basedhalfopen. Raw coordinates remain zero-based/header-
inclusive/half-open. All corpus data exposed; retrospective map validation,
not an untouched raw holdout. Shared route can redistribute rawprefix/suffix.

Independent check: matrix transpose with holes vs index loops, all route maps
and column contents, plant inverse/source/key/no-double invariants, independent
case-preserving normalization, scalarCounter LM selected scores, all fixed map
texts and suffix accuracies; source/model/code/plan/corpus hashes. Model-table
builder shared; nonselectedrestart keys/proposals not independently audited.
Any readable text still needs complete review and distinguishing validation.
Stop after fixed outputs. No reading/model expansion after incoherent text.
