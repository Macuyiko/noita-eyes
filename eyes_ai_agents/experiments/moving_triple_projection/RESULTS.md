# N721: Projected S9 triple geometry followed by complete physical frame validation

**INCONCLUSIVE_NO_EXCLUSION. No actual key, plaintext or language recovered.**

## Frozen model and scope

Ciphertext determines initial-slot token edges. Each hypothesized repeated input word requires one S9 card permutation between the two head histories, inducing partial maps on their static triple addresses. Master fits the complete 84-triple chart and four card permutations, breaking only global S3 x S6 card-name gauge. A proposed chart requires full physical replay over up to 4,320 initial head frames; at most eight complete charts per phase. Geometry alone is not a physical key.

Sole actual corpus: `data/corpus.json`, all 1,036 symbols. Coordinates are
zero-based, header-inclusive, half-open. First symbols are ordinary emissions
under this model; their actual function is unestablished. Four input-word
equalities are hypotheses: E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50). They are not ciphertext facts.
Read PLAN.md for the pre-evaluation model, falsifier and budget.

## Search and recovery gate

Each actual/control phase had a nominal 180-second budget, 16 workers,
no hints and default presolve. Recorded phase time includes model/solver
shutdown overhead; native termination can overrun the requested limit.
Actual was evaluated first, then the same two full-length exposed N718
positive sources (718000/718001), with their keys withheld in recovery.
They preserve panel lengths, the first-three-symbol profile, all four
input-word ties, all 83 output symbols and no adjacent equal outputs.
All data were previously exposed: there is no blind prediction split.
Search seed: 721. Driver elapsed: 542.256s.

| Phase | Status | Phase seconds | Search begins (s) | Branches | Conflicts |
| --- | --- | ---: | --- | ---: | ---: |
| actual | UNKNOWN_NATIVE | 180.408 | 1.9 | 1502835 | 6800 |
| source_0 | UNKNOWN_NATIVE | 180.482 | 1.96 | 31907 | 0 |
| source_1 | UNKNOWN_NATIVE | 180.474 | 2.0 | 1379976 | 7269 |

Both unknown-key recovery controls passed: **False**.
Supplying the known source keys/charts passes both full physical replays;
this validates bindings and does not demonstrate unknown-key recovery.
Tiny calibration cases: 16. The separate stdlib auditor
checks input/code/log hashes, literal transport, solution constraints and
complete positive replay/inverse paths; see audit.json and audit.py.

UNKNOWN does not exclude the family or refute the word hypotheses. Increasing
runtime alone is not an identified recovery strategy. No fitted language
objective, key or plaintext score is claimed.

## Exact receipts

Result SHA-256: `e332cb6297cb40231307afabb5094a8ea9d575e7141de6f44b96513dd2f50c9d`.
Auditor SHA-256: `89a5c0643c913a27503881701c575f90e82999a4b8bda2ec2594b196fef79081`.
Exact input, source, code and model hashes are in result.json and the per-fit
JSON receipts. All search logs retain presolve/search diagnostics. No old
workspace code is executed.

## Projection limitation identified after launch

The word maps leave some initial-slot tokens unconstrained geometrically:
actual [10,36,39,59,60]; source 718000 [9,56,58]; source 718001
[7,17,39,51,56,59,60,61,82]. A returned complete chart makes arbitrary
choices for these fillers. Eight full charts could therefore mainly explore
filler completions rather than eight materially different active geometries.
The frozen run is retained unchanged. A future completion search must treat
these free assignments explicitly and be calibrated separately. This is a
potential limitation, not an explanation established by the timeout.
