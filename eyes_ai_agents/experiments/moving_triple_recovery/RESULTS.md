# N719: Full nine-card head histories and sparse last-occurrence tile transport

**INCONCLUSIVE_NO_EXCLUSION. No actual key, plaintext or language recovered.**

## Frozen model and scope

All 1,036 cells have explicit nine-card head permutations. Each selected position triple is stably extracted; the emitted tile moves to the previous blank. Its next destination is the blank left at its last occurrence. Four assumed repeated input words tie command masks. One common identity head and arbitrary common initial tile board; 80 allowed commands. No language or letter map.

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
Search seed: 719. Driver elapsed: 614.869s.

| Phase | Status | Phase seconds | Search begins (s) | Branches | Conflicts |
| --- | --- | ---: | --- | ---: | ---: |
| actual | UNKNOWN | 200.558 | 23.04 | 839598 | 53907 |
| source_0 | UNKNOWN | 203.606 | 26.01 | 2609489 | 4389 |
| source_1 | UNKNOWN | 205.742 | 25.2 | 825383 | 61178 |

Both unknown-key recovery controls passed: **False**.
Supplying the known source keys/charts passes both full physical replays;
this validates bindings and does not demonstrate unknown-key recovery.
Tiny calibration cases: 32. The separate stdlib auditor
checks input/code/log hashes, literal transport, solution constraints and
complete positive replay/inverse paths; see audit.json and audit.py.

UNKNOWN does not exclude the family or refute the word hypotheses. Increasing
runtime alone is not an identified recovery strategy. No fitted language
objective, key or plaintext score is claimed.

## Exact receipts

Result SHA-256: `a77d22074f0ca865d6090b3efa968e017676406997e0dc5a3e8c40da6cbcaa85`.
Auditor SHA-256: `57488a53b91f99a28332a579c883e04da78e2c785c142aed64383e373c843420`.
Exact input, source, code and model hashes are in result.json and the per-fit
JSON receipts. All search logs retain presolve/search diagnostics. No old
workspace code is executed.
