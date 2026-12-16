# N681: sparse ternary arithmetic for the shared affine chart

Frozen before substantial fits, 2026-11-12. Same conditional common-chart
AGL(2,9) on 81 grid labels plus two separate extras, four corrected trimmed
read-head/equal-input hypotheses as N676. No plaintext, language, historical
mechanism or equality policy is established. All maps must be invertible.
The sole full corpus is data/corpus.json, all 1036 previously inspected symbols.
Coordinates are zero-based, header-inclusive, half-open; the four windows
remain (E2,39,E2,74,32),(E4,57,E5,58,33),(E4,68,W4,71,34),
(E1,33,W1,33,17), with offsets 1..L-1 used for each partial map.

Question: can a substantively different native representation recover a full
shared coordinate chart where N676's 9x9 arithmetic tables/inverse chart
failed its source gate? Changes: F9=F3[i],i^2=-1 field values represented by
two ternary digits; products use small integer multiplication plus signed
linear equations modulo 3. Encode only labels mentioned in the partial maps;
unused labels can fill unused positions afterward. No inverse permutation
variables. One AllDifferent on the active packed chart enforces injection.
An exhaustive invariant-extra-pair selector supplies each active label's
grid flag/ordered extra tag. Gauge/line-fixing/Frobenius rules remain N676's.
Select extra pair, stutter parameters, then other matrix/translation field
parameters in a partial fixed search strategy, with 16-worker CP-SAT portfolio.
These are inference changes, not an enlarged budget or changed cipher family.

Native solver: ORTools 9.15.6755, seed681, num_workers16 for F9 fits, no hints,
PARTIAL_FIXED_SEARCH, first solution, 600 nominal total seconds including
model construction. Save complete progress logs, search-start/presolve stats,
branches/conflicts, worker configuration and exact model/input/code hashes.
One worker is permitted for tiny F3^2+2 exact-oracle fixtures only. No competing
heavy solves. UNKNOWN is not an exclusion; unrun target stays unrun.

Calibration: eight fresh full F3^2+2 charts, seeds681100..681107, four affine
positive/four non-affine transposition negatives. Check against all720 gauge
charts each using frozen N676 small oracle and an independent audit. Test
all81 F9 scalar multiplication pairs with exact independent polynomial
arithmetic. Fresh source681000 uses N676's frozen random chart/map generator
with the actual three partial-map domain counts, ten observed stutter-fixed
labels and a moved three-point chain plus one other moved edge. No topology
repair, source resampling or truth hints. Record actual component coverage.
This is a relative-map embedding fixture, not a complete cipher plant.

Run a separate full-chart-pinned 10-second diagnostic to check the encoding;
never count it as recovery. Then start a fresh blind source model, with no
chart/coefficients/extra pair supplied. Gate success is any full injective
chart with invertible maps replaying every source edge, not raw-key identity
or reconstruction of the planted unobserved edges. Only then admit actual
native fitting under the same 600-second configuration. A target witness
would prove compatibility only, not solve the Eyes. Native INFEASIBLE needs
independent proof before a model exclusion. Failures remain UNKNOWN.

Independent audit: regenerate source from its seed, verify field and gauges,
tiny complete-chart decisions, recovered full charts on every supplied edge,
unused-label completion, parameter/log/gate integrity and hashes. Reuse only
small frozen current-workspace functions; no old-workspace dependency. No
language/crib fitting, untouched holdout, significance or forecast is claimed.
Freeze all choices before target outcomes. Record ledger and run baseline
verifier. N679/N680 closure survivors are not given as known chart parameters.
