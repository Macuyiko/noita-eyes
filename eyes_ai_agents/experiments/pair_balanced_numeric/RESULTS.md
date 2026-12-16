# N688: search reached; source recovery remains unresolved

The paired ten-minute run ended UNKNOWN after 600.608 seconds. It found
543 candidate graphs, all rejected by necessary geometry checks; call 544
timed out. No complete card chart was recovered. The fresh control and actual
Eyes fit remained unrun because the paired source-recovery gate failed.

This is the conditional thirteen-card unordered-pair (78+5 auxiliary symbols)
model under four corrected, trimmed equal-input-word hypotheses. These are
model assumptions, not established plaintext equalities. The paired input is
the already exposed N686 seed 686000, not blind recovery evidence. The complete
1036-symbol corpus remains unchanged; coordinates are zero-based,
header-inclusive, half-open. PLAN.md freezes scope, budget and admission rules.

## Native phase evidence

All 544 native calls reached search. Across them, CP-SAT reported 91,365,726
branches and 329,908 conflicts. Search started 0.01--0.55 seconds into each
call. The last UNKNOWN call itself reached search at 0.44 seconds and reported
4,713 branches, so its timeout was not wholly spent in presolve.

Summed logged time before search was 118.20 seconds out of 504.877 native
seconds. N686 had spent 411.66 of 538.523 native seconds before search.
These totals include setup before search, rather than measuring presolve alone.
N688 enables top-level presolve on its first call only; subsequent calls disable
it, but still construct fresh solvers and incur internal setup. This is not
persistent learned-state reuse.

The other deliberate change distributes new claw cuts round-robin across
centers. All 83 centers received cuts. There were 69,504 claw inequalities and
7,588 exact integer Gram inequalities; no whole-graph no-goods were required.
The base model retained 2,372 Boolean variables and 2,289 relation classes,
with no new cut variables. Sixteen workers, seed 686, no hints, and a total
600-second budget matched the frozen plan. Since two changes were made,
the comparison does not isolate either change's causal effect.

The setup bottleneck improved, but this did not produce source recovery.
Graph counts and branch counts are not evidence of proximity to a valid key.
UNKNOWN does not exclude the model. Further incremental time/seed/encoding
tuning of this branch needs new identifying information or a substantively
different inference principle.

## Verification and receipts

The independent audit passed in 14.648 seconds: 5,760 tiny chart assignments,
candidate conditions and retained earlier cuts, exact integer certificates,
known-source sum-of-squares checks, phase logs, presolve flags and failed-gate
behavior. Passing these checks validates the experiment, not the cipher model.

- Direct input SHA-256: `a009f8ba0640c28730e283220fda21f19b7b69cb206b599aa069f1a513a21468`.
- Result receipt SHA-256: `da2b1df54937d8dfa94c5d5bb63d3b28f84b6bee4f092fcbfe048569f86c3cb7`.
- Independent auditor SHA-256: `e97ad763e01a9bc98ffc629d044953255c5f1bf14c9d2c94c76f97cbfc823d45`.
- Frozen source-audit helper SHA-256: `f4765841d9b4fc3e76b54d048430685b8944ed0894a9b6a0c221a4e9282511f7`.

`result.json` records input, corpus, code, helper and source hashes;
`paired_fit.json` records every native model/log hash and phase counters.
`audit.json` records the independent checks. No mechanism, key, plaintext or
language is established.
