# Forecast across the W4[67] junction with one compact physical update

Previously exposed data, sole input data/corpus.json. Zero-based raw,
header-inclusive, half-open. Freeze before scoring. Local model of N1068:
83 cards, readable heads 0..36; emit P[h]; ordinary nonzero h rotates by
37, zero uses Mongean (82,80,...,0,1,...,81) as new-to-old slot map.
Use independent arbitrary entry decks for E5 at 33 and W4 at 34. Require
identical selectors for their 33 left cells, the inserted W4[67], then 33
identical right selectors. Both inserted modes are allowed; run disjoint
witness counts by mode. E4[46:65) is a third copy aligned with W4[48:67)
with independent entry. A consistent partial label bijection here can be
completed for any feasible E5 slot history; verify this during replay.
No E4 right cells, no entry-order cribs, no historical-key assumption.

Frozen forecast conditions on E5[33:99), W4[34:68), E4[46:65) ONLY.
E5's right symbols are observed covariates: output a set for each distinct
E5 right label, not a claim to predict both ciphertexts from nothing. All
W4[68:101) targets sealed from engine, search and stopping. No complete
right triangle or N1068 fitted keys supplied. Separately report left-seen
vs left-new source labels. Group repeated queries (not independent). Test
the whole forecast with an independent physical replay for every asserted
possibility; differing witnesses need not coexist in one decryption.

Method: sample trigger flags for the E5 trajectory; given flags intersect
exact root-slot domains at its reads and find an injective matching. Put
the decks in the frame just before the insertion. The W4 entry is then
pinned on every slot naming a left pair. Try each legal inserted head,
binding its old label. For right E5 root slot q the W4 partner equals the
old W4 card at U[q], with U the inserted update. Any still-free W4 labels
are interchangeable. Save witnesses covering new outputs. This gives
constructive lower bounds, not exclusions from a sampling miss. Upper
bounds: both possible moves are derangements, so an old partner cannot
stay fixed; the first right read cannot equal the inserted label. Only
deductive exclusions get scored as predictions. Stop at upper saturation
or 500,000 schedule draws per dataset, deterministic seed, 2 CPUs or less.

Calibration: two fresh local synthetic plants with correct shared heads,
known entry decks and opposite inserted modes, plus one global card-name
permutation of the target (same budget). Keep truth out of fitting. Expose
held answers only after writing frozen masks. Score breadth against an
83-label unconstrained baseline and check forced exclusions against all
three held panels (two plants, one real); reserve no credit for triangle
identities or overlaps. If >=75 possibilities are physically witnessed on
average, drop this local model as a useful predictor without a shared-reset
constraint. An uncovered answer outside a lower bound alone is UNKNOWN.
