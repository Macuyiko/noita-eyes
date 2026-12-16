# N673: full direct-CNF model remains unrecovered

UNKNOWN, zero keys, source reserve gate failed; actual Eyes search not admitted.
Fit timer603.002 seconds against600 nominal; the recorded control appears about
76 seconds after the terminal fit checkpoint due to further object/process
cleanup. No mechanism exclusion, plaintext, language or historical key claimed.

Same83card D33/S8/K41 common arbitrary reset, read h in0..40, swap h/h+33,
rotate right8. Raw0 external; retained t=raw t+1. Three primary trimmed
input-word hypotheses with untied entries. All1036 raw cells loaded,1027 retained.
Train global0,1,2,6,7,8:667 retained; reserve3,4,5:360. All target data exposed.

Fresh source673000 uses the same direct fixed random/greedy head-class coloring
on full exposed target topology/copy words, including reserve.83 eyes overall
and in training,41 training heads. No optimizer/resampling/coverage repair.
Reserve is retrospective structural conditioning, not pristine historical holdout.
First physical training key plus training-only injective input-name alignment
would have been frozen before360 reserved physical predictions. No key means
no alignment or prediction. No selection among keys or gate rescue.

Frozen N672 one-hot/sequential-AMO/support/touch encoder, pycryptosat5.18.0,
CryptoMiniSat16threads, defaults/no seed override, no hints, one native call.
All physical shared-swap constraints present before solving. Root injectivity,
all20,098 nonselected-card transitions, exact selected-card/read-window relations,
and the word-position quotient.19,028 position variables/19,020 binary pairs,
3,124,773 Booleans and12,408,575 input clauses,285,387,701-byte CNF.
Encoding26.655 seconds; native-call interval576.279 seconds includes writing
the44MB encoding schema before invoking the native API. Internal branch/conflict/
presolve statistics unavailable; none inferred. Observed working set near22GB,
below90GB abort threshold, with about15 cores active on average. No competing
heavy solver. Distinct sources prevent causal speed comparisons to earlier runs.

Independent audit regenerates source draws/topology and literal physical deck
positions. Recorded primary literals, sequential-AMO auxiliaries and touch
variables extend the known source key to all3,124,773 Boolean values. Every
one of the12,408,575 INPUT clauses is directly checked true. This certifies
that the source CNF is satisfiable despite native UNKNOWN; it is a supplied-key
encoding check, not blind recovery or prediction. It does not check native
learned clauses or identify the game's cipher.

Twelve eager5/7card cases agree with30960 exhaustively enumerated keys. All15
valid keys are preserved; their known Boolean extensions satisfy14150 clauses
in cumulative checks. Prior frozen N672100 binary cases/492 exact-coupling
assignments are reused with hashes, not presented as fresh independent samples.
Audit also checks any returned positions/keys, gate and full source. PASS.

The fit completed before a receipt-only helper-path typo raised AttributeError.
Executed code is preserved as run_executed.py. finalize_receipt.py corrects
R.HELPER to B.HELPER in the future producer, pins both versions and records
postprocess.json. No model, parameters, native result or gate changed; no solver
rerun. The corrected producer completes receipt generation on future execution.

This full physical schedule closes the untested schedule left by N672's lazy
partial masters, but still supplies no recovery. Further unchanged arbitrary
deck-key budgets lack demonstrated payoff. Revisit needs identifying structure
or materially different inference; do not turn UNKNOWN into an exclusion.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Full source:4ca6530440666aaa7d0dae98a7f8ae4a11bc3b27d625b85840cb76440169bd44
- Source heads:69c3aed1ab6c104a4aa985b0e5086be6c382ed4b8a8c161ee66a5dd6002c6c45
- Source key:ac5bb6c6409e2ffa3b0a5d60592ebeefde1effafb510aebdde580eaef8b7bec5
- Full CNF:fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0
- Known Boolean extension:72818bb8aed11d334af5bb7066b04dfb436aed29fa5d312e742fc3233eda9ca3
- Receipt:ab550c9de26d56b3a956cdf5e88a273128e89cd29a7da145e452b83a7a8c5f87
- Audit code:d477159a3f8b03d6fa0096138ffe0bb0d75d2e6cc7548d6a1f9b520acacbf4d8

Receipt pins corpus/helper/encoder/plan, executed and corrected producers,
receipt correction, reused prior checks, source/preflight/control and every
schema/clause/checkpoint file. Reproduce the audit without native packages:

```text
uv run --no-project python -B experiments/naugam_eager_cnf/audit.py
```
