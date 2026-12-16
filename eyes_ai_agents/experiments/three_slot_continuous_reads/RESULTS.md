# E2 rules out the continuous E1/W1 stutter under the fixed opening

E1 and W1 alone can use the same operations across all 21 cells of
raw [29:50), including the four differing ciphertext cells. One common
deck replays 52 body symbols in each panel with that hypothesis. The
fixed N1005 chart and 24-operation N1203 opening were used throughout.

**The same hypothesis is infeasible when E2 must also replay 52 body
symbols from that common deck.** It fails with or without the full-body
projections. This contrasts with the verified N1205 replay of 52 symbols
in all three panels, which imposes the 17 equalities only in the literal
matching runs. Under these fixed settings, keeping both literal runs
tied requires at least one differing operation in raw [33:37).

## Where the constraint bites

| Exact test | E1/W1 body length | E2 body length | Eyes result |
|---|---:|---:|---|
| Shared opening, first burst and required cut map | 28 each | — | Fit in 0.46 s |
| Two panels with all 21 tied operations | 49 each | — | Fit in 3.37 s |
| Two panels with all 21 tied operations | 52 each | — | Fit in 6.94 s |
| Three panels without projections | 52 each | 25 | Fit in 0.81 s |
| Three panels without projections | 52 each | 40 | Fit in 12.99 s |
| Three panels without projections | 52 each | 52 | Infeasible in 41.46 s |
| Three panels with full-body projections | 52 each | 52 | Infeasible in 30.34 s |

The frozen 52/52/40 witness reads 58, 58 and 42 symbols in the full
panels. Consequently the first impossible E2 horizon, with E1 and W1
fixed to 52 symbols and the stated word equality, lies between 43 and
52 body symbols inclusive. The exact point was outside the test.

## How the checks work

The shared E1/W1 operations preserve the relative label map from the
deck before raw 29 through the deck before raw 50. That map must contain
16 observed pairs, including the nonidentity pairs 40→25, 51→26,
65→54 and 26→20. A separate local model verifies that eight branch
reads over raw [25:29) can produce all 16 required pairs while
preserving the common opening. The projected cut map and the later
physical reads are also jointly feasible on the pair alone.

The matched synthetic control uses the same panel lengths, opening,
raw-25 branches and equal-ciphertext mask over the first 56 body
symbols. It enforces the same full shared-operation span. It does
not match all numerical repeat patterns. Its 52-symbol three-panel
fit completes in 7.75 seconds, and both shorter encodings pass their
controls. The first 52-symbol target search enters search at 1.29
seconds. The corresponding target without projections enters search
at 1.02 seconds and reports 127,408 conflicts and 586,208 branches.
The two negative results are CP-SAT terminal verdicts. The audit
checks their logs and independently replays every positive witness.

All target data was exposed. Coordinates are zero-based, header-inclusive
and half-open. The exclusion keeps the common raw-1 reset, N1005 chart,
frozen opening word and the E1/W1 tying hypothesis. Other openings,
charts and mechanisms remain open. The first standard-library audit
attempt imported the solver transitively. Removing that import allowed
the independent replay to run without solver dependencies.
