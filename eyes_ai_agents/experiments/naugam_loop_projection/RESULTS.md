# N670: exact binary-loop system has a certified assignment

The necessary binary position system is SAT. This is not a physical deck/key
witness, recovered mechanism, plaintext or language. It does not exclude the
D33/S8/K41 example. No physical key was fitted or inferred.

Same83card common-reset/read h/swap h,h+33/rotate right8 mechanism, h in0..40.
Full1036 raw/1027 retained cells, all nine panels, data/corpus.json only.
Raw0 external; retained t=raw t+1. The three primary trimmed input-word
hypotheses remain assumptions; entries untied. All target data already exposed.
No language/parameter/policy/key selection or training/holdout prediction.

N669's quotient identifies physical positions implied by observed card maps
through the hypothesized words. Retain its unary and intersected binary
relations; omit occupancy cliques. Every per-card nonselected movement is still
only a possible partner move, independent of the actual emitted card's head.
Thus this is an exact SAT test of a necessary relaxation, not of the cipher.

Existentially remove variables with0/1/2 neighbours, projecting unary domains
and composing/intersecting binary relations. Store reconstruction information.
Parallel paths merge, improving N669's topological25-junction/38-path inventory:
the target's32,223 variables and32,222 binary pairs reduce to23 core variables,
35 pairs and90,894 allowed pair entries. Reconstruct all32,223 position values
after solving the core. Original constraints are checked, not just the core.

Target total2.882 seconds; native CP-SAT9.15.6755 OPTIMAL/first SAT assignment
in0.664 seconds,16 workers,seed670,no hints,600 nominal seconds.302 branches,
zero conflicts. Phase log: search starts at0.60 seconds with16 workers. About
0.60 seconds precedes search; this includes presolve and setup, not a separately
measured pure presolve duration. Raw callback text and summary are retained.
Result's log hash covers normalized callback text; receipt pins actual Windows
file bytes. No UNKNOWN/timeouts in the corrected run.

Controls:100 fixed-seed arbitrary tiny binary CSPs match19,044 exhaustively
enumerated assignments, including cyclic/core cases. Previously exposed full
physical sources668000 and667000 preserve their known physical assignments
through projection and yield binary SAT in2.148/3.073 seconds. Their cores have
15/29 variables and23/44 relations. Same budget and first-assignment policy.
These are correctness controls, not predictive recovery.

Independent audit uses N669's separate word-map/component builder, checks every
original unary/binary relation and every returned assignment, re-enumerates
tiny cases, and checks literal known source decks. PASS. No trust in variable
elimination is needed for the positive target certificate: it directly satisfies
the independently rebuilt original system.

The returned target assignment has840 live-state occupancy collisions, starting
at state0, and6,973 actual-swap transition violations. Its83 root cards occupy
only50 distinct positions. The first swap violation is prefix edge0->1, card80,
position56->64 while the actual selected swap would require31. These diagnostics
refer to this one certificate, not all satisfying assignments. The certificate
therefore cannot represent a cipher state. N669's occupancy filtering was not
claimed to make every assignment injective; its constraints were omitted here.

Revisit needs actual selected-head/partner coupling or identifying construction
information; another loop-only contradiction search cannot contradict this SAT
certificate under unchanged constraints.

## Implementation correction before evaluation

The first implementation was stopped during the first full source before any
source/target native result: its known-control check reused a neighbour-loop
variable when addressing the composed pair. `run_v1.py` and `abort_v1.json`
preserve that attempt. The corrected producer fixes the check and uses a priority
queue/cached transposes to implement the same elimination order efficiently.
Tiny oracles and both full controls were rerun before target evaluation. This
was an implementation correction, not a changed model, seed or equality policy.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Target assignment:fe7a99b3c953c607f59a9b88557229af417263a257cd4cdf787e6817e32b19f8
- Receipt:43daa255aca5979ea825cf1386128e0cb8331fea526d268c3ce053ba34361dd2
- Audit code:266b4a43004aac8578f99ee0c2334e2322085f37fb73f66b9eedb2807e7373af
- Aborted-attempt record:467df0b9ceab0733f2712da463150271d63ba2e6eda56a1e7a81634e130fd3e1

Receipt pins corpus/producer/plan/helpers/source/key-bearing input files,
all logs, preflight/control/target records. Audit additionally pins the aborted
producer/record and independent builder. Reproduce the audit without ORTools:

```text
uv run --no-project python -B experiments/naugam_loop_projection/audit.py
```
