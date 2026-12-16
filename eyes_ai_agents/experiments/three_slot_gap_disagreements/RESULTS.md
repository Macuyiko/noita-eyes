# Minimum disagreements between the E1/W1 matching runs

**Exactly one differing operation is sufficient.** The best three-panel
replay keeps the operations equal at raw 34, 35 and 36 and differs only
at raw 33. All 17 literal-run ties still hold. The absence of any
four-tie witness was established in N1206 under the same assumptions.
The solver reaches the allowed maximum of three ties in 134.6 seconds,
with search starting at 1.16 seconds.

The fitted deck preserves one relative label map across raw [29:33)
and a different map across raw [34:50). Before the differing operation,
70 of 83 slots agree. After it, 64 agree. The frozen starting deck
reads 53, 59 and 52 body symbols in E1, W1 and E2 respectively.

## Which position can differ?

| Only differing raw position | Exact outcome | Solver time | Search start |
|---|---|---:|---:|
| 33 | Fits | 1.33 s | 1.02 s |
| 34 | UNKNOWN | 55.43 s | 1.22 s |
| 35 | Infeasible | 34.83 s | 1.21 s |
| 36 | Fits | 38.67 s | 1.17 s |

Raw 33 and raw 36 are both compatible. The raw-36 witness agrees in
65 slots before its first common piece and 64 before its second. Its
frozen replay lengths are 53, 52 and 52. The infeasible verdict at raw
35 only excludes that position as the **sole** difference. Raw 34
remains unresolved.

## Scope and checks

The model keeps the N1005 chart, one shared deck before raw 1 and the
N1203 24-operation opening. E1, W1 and E2 must each replay the first
52 body symbols. The two literal matching runs in E1/W1 remain tied.
The four optional ties are zero-based raw positions 33, 34, 35 and 36.
The objective counts equal operations there.

Every continuous piece of equal operations preserves a relative
label map between the two decks. The model uses this fact to relate
the slots of the two later read labels at the start of each piece.
These position equalities apply only when the optional operations
connecting the start to the read are equal. Both positive witnesses
and their shared pieces are independently re-encoded.

The control recovered all four gap ties in 1.55 seconds, using its
previous 52-symbol fit as the hint. The prior N1205 target deck gave
one tie, at raw 36, as the starting witness. N1206 had already
excluded four simultaneous ties in this exact chart and horizon.

The model uses no full-body projections. The three complete bodies
are used to check continuation with each returned deck frozen.
All 1,036 target symbols were previously exposed. Positions are
zero-based and header-inclusive. These are statements about operation
codes in the specified model. The plaintext remains open.
