# Asymmetric prior use at the end of a shared opening run

Freeze one statistic before calculation. In raw [1:50),
a split qualifies if two panels differ immediately after
at least four consecutive identical aligned cells.
Collect all qualifying (panel, split position) events
once. A current label counts if it previously appeared
in exactly one of the two panels, for any qualifying
partner. Record own-only and other-only as diagnostics.
Earlier positions include raw0. Use all pairs and all
qualifying runs in the fixed range.

Use 128 independently seeded conditional relabel walks,
5,000 proposals each. A move swaps two entire label
classes within one panel. Require equal class sizes,
keep the panel's first label and all labels occurring
in aligned literal matches fixed, and reject any new
aligned equality. Thus preserve all within-panel
repeat patterns and temporal context up to renaming,
exact pooled symbol counts and panel supports, all
first symbols, and the complete aligned match/mismatch
matrix. Apply the same scorer to actual and controls.
Report unique split views and score variation, not an
exact p-value or plaintext inference. These are
descriptive, nonuniform, retrospective controls.
Test explicit own-only and other-only plants, and
independently audit controls and event counts.
All 1036 cells loaded, previously exposed.
