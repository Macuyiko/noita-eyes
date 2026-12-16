# Ciphertext-only packed affine chart and common-reset search

Model: N646's calibrated13-card pivot histories, all66 pair heads and5
static auxiliary inputs. Every panel shares an unknown initial deck.
Decode numeric eye c as v=(a*c+b) mod83, a1..82,b0..82. v0..77 is the
lexicographic unordered card pair; v78..82 is one of five static auxiliaries.
Test raw payload offsets h0/1/2 as separate common-reset hypotheses.
No PT ties, language, alphabet reduction, numeric crib, or IV-derived
panel resets. All1036 corpus cells retained; all previously exposed.

All6806 affine charts per framing. Colexicographic packing is included
up to reversing card identities and v->77-v (also affine mod83, preserving
the auxiliary5set). Reversing the nonpivot position order conjugates the
opposite fixed three-cycle orientation to the forward one. Neither
equivalence includes input-dependent orientations or arbitrary eye charts.

Training panels0,1,2,6,7,8 only; reserve3,4,5 never screens/fits a key.
Early exact checks: pair-only repeats, initial-pivot coverage, and common
pair-prefix fork coverage (a pivot after a shared pair-prefix must avoid
every immediate next pair at that fork). Auxiliary steps do not affect
card states, so they can be removed when checking shared pair prefixes.
Save raw witnesses for these exact rejections.

For remaining configs run N646 sparse CP on first40 pair events per train
panel,5 seconds one worker seed646. INFEASIBLE rejects this prefix scope.
Otherwise run the full train model,60 seconds. UNKNOWN is never exclusion.
Only full-train witnesses count as keys. Freeze all keys before reserve
decoding; choose the first in deterministic (h,a,b) order as selected key.
An unprocessed/capped config remains UNKNOWN. No parameter or cap changes.

Budget600 wall seconds per dataset including prechecks/model construction.
Native cap min(registered limit,remaining wall budget); stop admission of
new solves at exhaustion. Exact preprocessing covers all20418 configs.
One fresh physical calibration source647000 uses a random affine chart,
random common initial deck and iid71 codes, target lengths. Same entire
family/order/budget as actual, no true-chart prioritization. Gate: complete
family search, generating chart h0 survives, and first selected frozen key
recovers all363 reserve input codes exactly. If gate fails, actual unrun.
N646 already checked four fresh given-chart sources; this separately checks
unknown-chart selection. No statistical significance is claimed.

Save input/key/code hashes, all precheck certificates, native statuses,
keys and selected reserve decode. Independent audit rebuilds every numeric
chart/precheck from raw data, regenerates the calibration physically,
replays every positive train/reserve key, and checks packing/orientation
equivalences on tiny states. Large native UNSAT reports are not independent
proofs unless separately certified; report this limitation explicitly.
Raw zero-based/header-inclusive/half-open, named payload offsets. Header-
dependent panel initialization and arbitrary pair charts remain outside.
