# Three-card cycles escape all six exposed single-swap traps

N808 examines exactly the six N807 positive-score endpoints. Fixedp83,D33,S8,
K41, common reset, raw0 external, no PT ties. This is a targeted diagnostic on
two exposed synthetic sources807000/1, not fresh-source confirmation or an
Eyes fit. All1036 corpus cells loaded; each source has817 training-prefix and
210 reserved payload cells. Shared-prefix topology and reserve had been seen.

Each endpoint received a complete scan of all183762 three-card key cycles,
both directions for all triples. Same illegal-training-head objective and
lexicographic first minimum, batch4096. All scans completed in39.434s total,
within180s registered budget. Exactly one strictly improving best cycle was
applied per endpoint, followed by unchanged strict single-swap descent.

| N807 trial | Start kind | Original score | Improving cycles | Best cycle score | After swap descent | Illegal reserve |
|---|---|---:|---:|---:|---:|---:|
|0|16 swaps from source|50|1|49|49|32|
|2|originally random|153|25|149|144|88|
|3|originally random|152|9|149|142|111|
|4|16 swaps from source|60|8|55|55|54|
|6|originally random|152|6|149|149|90|
|7|originally random|154|10|151|151|100|

There are59 improving cycles among1,102,572 evaluated candidates. All six old
traps have explicit improving three-card witnesses, but every final key is
another positive-score single-swap local minimum. No key/source-head recovery,
zero training fit or reserve success. Reserve was not used for selection;
trial3's reserved score worsens110->111 despite training152->142. Do not rank
these exposed keys as more historically plausible from their training scores.

Post-selection explanation (not a changed optimizer): a three-card cycle can
be implemented by two swaps, with three possible first swaps. For the chosen
best cycles, the minimum first-swap score increases are1,6,12,1,5,1 in table
order, before the net improvement. This explains why these particular exits
are inaccessible to strict descent, including neutral first steps. It does
NOT prove that all exits require uphill steps or that these are globally
minimal barriers; other cycles and longer neutral paths were not analysed.

Thus the single-swap neighbourhood was restrictive at all six saved traps.
Coordinated moves can descend further, but one3-cycle does not establish a
practical recovery algorithm. No second cycle, restart, annealing, modified
objective or actual/control fit was run. Starts within a source are not
independent cipher replications; these start-information comparisons are not
ciphertext null controls or significance estimates. Naugam remains open.

Independent audit PASS: ordered-tuple enumeration verifies exactly183762
distinct oriented cycles; all120 permutations and20 cycles of five embedded
slots give2400 literal-vs-batch short-prefix score checks. Fixed first/middle/
last candidates in every batch, all chosen cycles and saved paths were checked
with literal rotating-deck physics. All3403 neighbours at each final key were
rescored independently (20418 evaluations), certifying the six new minima.
Source-head/reserve/endpoint hashes checked. Histogram totals/completeness are
verified, but the auditor does not independently replay every one of the
1,102,572 full-length cycle scores. The producer and hash-pinned N806 evaluator
provide that exhaustive scan; explicit checked witnesses alone establish the
positive escape claim. Audit elapsed6.876s, NumPy2.3.4.

Raw coordinates zero-based/header-inclusive/half-open, raw0 external. Corpus:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Source/prior/code/dependency and candidate/endpoint key hashes are retained in
result.json; audit.json pins result and independent checker. No exclusion,
plaintext, language or historical mechanism claim follows.
