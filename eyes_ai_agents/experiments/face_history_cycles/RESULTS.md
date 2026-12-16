# N711: exact face-history cycles constrain but reject none of five charts

Every tested fixed partition admits some cyclic face orientation and initial
per-card phase satisfying the E2 repeated-selector face-offset equations.
This condition does not rescue the N706 actual partition: N707 already rejects
its selected-position history. Position and face-offset equality are both
necessary. No new full physical key, plaintext or mechanism is established.

| Frozen partition | C3 orientation assignments before | After face history |
|---|---:|---:|
| Source708000 true key |1024|64|
| Source708001 true key |128|16|
| Source708000 N709 fitted key |2048|128|
| Source708000 N710 fitted key |1024|512|
| Actual N706 fitted key |262144|49152|

For the actual fixed partition this retains3/16of orientations, about2.42bits
of constraint. These assignments include orientation gauges; they are not
distinct plaintext keys or a count over all card partitions. The source fits
are dependent, exposed witnesses, not independent replications. Initial phase
root freedoms also remain. No statistical significance or uniqueness is claimed.

Method: initial phase variables alpha are free in F3. A card's emitted face
offset equals its chart face index minus alpha minus the number of previous
body selections of that card. Equal offsets give graph difference equations.
The existing four relative C3 maps express chart signs as18or fewer binary
component variables in these cases. Eliminate alpha by a spanning forest;
solve the resulting affine F3 equations with binary domains exactly using
meet-in-the-middle subset sums. Reconstruct signs and phase witnesses and
verify every aligned normal face offset. This is a new physical-history
condition, not more rank-only solver tuning.

Independent auditor derives chart parity directly by enumerating local sign
pairs on raw maps, reconstructs original count/phase equations from full raw
prefixes, eliminates unrestricted phases by Gaussian reduction, and counts
binary solutions using grouped free columns and binomial multiplicities.
It does not import the producer's forest or subset-sum solver. Counts agree
on all five cases.32tiny affine-graph cases (16planted/16inconsistent selfloops)
also match exhaustive binary signs and all3^n initial phases. Both known true
source signs satisfy the equations. PASS. Producer0.0272seconds standardlibrary;
no native solver or unknown-key fitting.

Actual solely unchanged data/corpus.json full1036, previously exposed. Raw
0based/header-inclusive/half-open; body[1:L), equal-offset hypothesis
E2[40:71)~E2[75:106). All four C3 relative raw maps constrain signs. Header
function not assumed. Cases and prior keys frozen in PLAN.md, original lineage
hashes and full affine equations/witnesses retained in result.json.

- Corpus SHA256:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Actual frozen key SHA256:c388ea592fb5face819d8949745ef19a087082b375215ca24dfcf0438a0316e9
- Result SHA256:b85b93c6c8c3927377ac462a54be25eea4f46fa594c1ffd3bd3bd18d557d5f99
- Independent auditor SHA256:670d9761b8e1012e5ae4aa4200985f2afb471f0033f46298f1aca28475e87fe6

The actual bottleneck is still card-partition/position-history inference. These
small orientation losses give no reason to expect adding face equations alone
will repair failed rank recovery. A distinct next method is lazy separation:
fit the fast local chart model, trace a rank conflict through previous-card
occurrence comparisons, and forbid the resulting equality/inequality cube.
Such a cut can reject every partition sharing that conflict trace, rather than
just the entire fitted key. Validate cut scope and planted-key retention before
using it; do not repeat unchanged failed full-history encodings.
