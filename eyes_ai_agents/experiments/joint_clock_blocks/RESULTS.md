# N70 — blind joint wheel/text block recovery fails all four gates

**No plaintext or exact mechanical key recovered.** All four positive fixtures
fail the frozen gate; selected texts recover only 8–66 of 1,036 characters and
retain 289–363 nonzero mechanical residuals. All eight positive/control runs
finish their full budgets. Independent audit passes, but the method does not.
Zero Noita fitting is attempted; no language or cipher family is excluded.

## Frozen method and what was actually enforced

Hypothesis: `q(raw_m[t]) + K[t] = s(letter_m[t]) mod 83`, with a bijective
83-label q, 26 injective letter slots in `[0:30)`, and an arbitrary shared
137-entry phase table. Ordinary first symbols, common origin, no homophony.
The language model is N68's pinned normalized order-3 English Markov model;
its prior completed model audit is an explicit inherited trust dependency.

Unlike N68, this method optimizes q/s/K and text together. Each sweep updates
the entire q by an 83-by-83 assignment, the entire slot map by a 26-by-30
assignment, then every column's phase/letter classes/phase. Each phase update
examines all 83 possibilities, and each letter update includes all affected
language terms through three future positions. The search maintains exact
column equality/inequality, q/s injectivity and the slot cap throughout.

**The clock equations themselves are relaxed during search.** The penalty is
`D = sum min(z mod 83, -z mod 83)^2`, where `z=q(raw)+K-s(letter)`. Exploration
uses `LM-lambda*D`, with lambda .001 to 2 and Gumbel perturbation temperature
4 to .01 over 120 sweeps. Selection uses the fixed final objective `LM-2*D`,
not the changing anneal objective or truth. This is perturb-and-MAP heuristic
optimization, not Gibbs/MH or a certified global solution. A relaxed selected
state is not a compatible clock; final compatibility would require D=0.

Each dataset receives eight independently seeded restarts and 120 full sweeps;
first strict best sweep-end state per restart, then best restart with earliest
tie. Initial states are saved but ineligible. No N69 linear repair, plaintext
reselection, extra seeds, anneal change, or post-evaluation refinement occurs.

## Complete selected outcomes

All counts are characters except D and the mechanical-error count. The 688/348
partitions are diagnostic partitions of a **full-ciphertext transductive fit**,
not training/held-out prediction. The baseline is the single most common given
letter in that dataset, counted separately on those partitions.

| Dataset | Kind | Correct 688/348 | Full correct /1036 | Baseline 688/348 | Nonzero mechanical residuals | D | Normalized q matches /83 |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | Exact-LM positive | 37/29 | 66 | 63/41 | 313 | 452 | 4 |
| 1 | Exact-LM positive | 6/2 | 8 | 78/44 | 363 | 654 | 5 |
| 2 | Frankenstein positive | 16/9 | 25 | 91/46 | 289 | 571 | 4 |
| 3 | Frankenstein positive | 22/10 | 32 | 87/49 | 303 | 506 | 4 |
| 4 | Paired shuffled control | 43/23 | 66 | 63/41 | 326 | 439 | 3 |
| 5 | Paired shuffled control | 21/7 | 28 | 78/44 | 324 | 576 | 12 |
| 6 | Paired shuffled control | 29/21 | 50 | 91/46 | 329 | 606 | 2 |
| 7 | Paired shuffled control | 23/23 | 46 | 87/49 | 348 | 545 | 3 |

Every selected state is below the constant baseline on both partitions and
mechanically inexact. The gate required ALL four positives to recover at least
90 percent full characters, beat both baseline partitions, and have zero
mechanical residuals. None passes any of those requirements. The q comparisons
are post-selection diagnostics under affine normalization with two guaranteed
anchors, not key-identification evidence. No supplied truth enters fitting.

The four fresh keys are generated from N70-domain-separated seeds. Two positive
texts are sampled from the exact frozen LM; two are consecutive 1,036-letter
passages of the pinned Frankenstein source at offsets 220000 and 230000. Sources
were already available, not new authors or historical holdouts. Controls shuffle
each panel's prefix and suffix separately, then encrypt under the SAME q/s/K.
They preserve labeled plaintext split histograms, shape and the mechanical
family/no-doubles property, not ciphertext motifs. These are language-dependence
controls, not structure-matched Noita nulls. All eight receive identical budgets
and selection rules, including after the first failed positive.

## Objective versus optimization

The post-selection supplied true key/text has D=0 and a better **fixed full
objective** than the selected state on every one of the eight datasets:

| Dataset | Selected LM | Selected LM-2D | Given true LM (=given true fixed score) |
|---|---:|---:|---:|
| 0 | -3286.539433 | -4190.539433 | -2112.762643 |
| 1 | -3375.520351 | -4683.520351 | -2188.131090 |
| 2 | -3361.263758 | -4503.263758 | -2089.177504 |
| 3 | -3403.115728 | -4415.115728 | -2172.104713 |
| 4 | -3306.493847 | -4184.493847 | -4106.272960 |
| 5 | -3348.383944 | -4500.383944 | -4060.089884 |
| 6 | -3361.014351 | -4573.014351 | -4164.541939 |
| 7 | -3296.192190 | -4386.192190 | -4117.717716 |

This proves the selected states are not globally optimal for the frozen joint
objective. It does NOT prove truth is the global optimum, uniquely identifiable,
or recoverable by this algorithm. It differs from N68's result where its wrong
selected positive texts outrank truth on language score alone. No oracle key,
text, restart or score is used to repair the failed gate. More local sweeps or
anneal/penalty retuning cannot be presented as N70 success.

## Preflight, accounting and independent audit

- 128 n7/alphabet3/cap4 fixtures: every q/s/phase/class-letter cost matches a
  separate scalar residual calculation, language weights match literal affected
  term scores, and cached replacements/full scores pass. Independent tiny LM
  construction uses explicit ngram counts and add-.1 row normalization.
- First 32 fixtures exhaust all 7! wheel assignments, 4P3 slot assignments,
  injective class-letter assignments and seven phases under frozen perturbations.
  These prove the block updates, not joint global optimality.
- Sixteen short two-restart/three-sweep fits are completely replayed by separate
  scalar code, including initial/best/final states, every history entry,
  schedules, counters and selection. Full-size fits are not replayed in full.
- Eight damaged artifacts are rejected by actual auditor guards: duplicate q,
  combined duplicate/out-of-cap s, changed phase with false residuals, wrong LM,
  wrong component score, wrong column equality/inequality, truth-bearing worker
  input, and wrong budget. The combined slot negative does not independently
  isolate duplicate versus range validation.
- Sixteen global raw-label renamings transport fixture 0's supplied key and
  exactly replay all cells. These are known-key invariance checks, not additional
  blind recoveries.

All 64 full restarts and 7,680 sweeps finish, totaling 1,067,520 Hungarian calls
and 2,104,320 phase enumerations (174,658,560 candidate phase scores). Each phase
enumeration is one explicit 83-case calculation, not 83 native cipher-solver
calls. Per dataset the fixed loops give 133,440 assignments and 263,040 phase
enumerations. Saved counters are derived from those complete fixed loops and
independently checked schedules/history; there is no separate native-call OS
telemetry or assumed SAT/CP conflict limit. No timeout or early termination
occurs; Hungarian is the only native assignment solver, not a cipher proof
solver. Worker-plus-inline-check time totals 104.905716 seconds, including
subprocess startup/compilation/checks, not pure optimizer time.

Eight fit gzip files total 366,194 bytes, worker NPZ inputs 2,337,473 bytes, and
truth gzip fixtures 21,803 bytes. All 192 retained initial/best/final states,
7,680 history entries, RNG schedule hashes and selections are saved. Workers
receive only raw grids/lengths, frozen LM arrays, n/alphabet/cap, sweeps and fit
seeds. Synthetic plaintext, q/s/K, source offsets and positive/control labels
are absent from the input files and are not imported by the worker/engine.

Standalone `check.py` imports no fitter or producer. It reconstructs all sources,
keys, controls and worker contents, verifies every retained state's literal
language score/residual/injectivity/class scope, validates seeds/history/budgets/
schedules/selection and exact full accuracies, and replays the complete tiny
preflight. Frozen model bytes and the previous N68 audit bind the inherited
large LM; this audit checks all its row normalizations but does not repeat
N68's full source-training derivation. The source and native modules used are
hash-bound with NumPy 2.5.4, SciPy 1.18.1, Numba 0.68.1 and llvmlite metadata.
This is not an exhaustive LLVM/BLAS/runtime inventory.

The audit passes its scope. It does not replay every full Hungarian assignment,
prove global optimality, authenticate meaning, rule out every possible side
channel, or establish a historical construction. Separate same-agent code is
not independent human replication. No preflight, dependency, execution or audit
failure occurred; no data or selected candidate was changed after evaluation.

## Reproduction and bindings

```text
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 --with numba==0.68.1 python -B experiments/joint_clock_blocks/run.py --preflight
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 --with numba==0.68.1 python -B experiments/joint_clock_blocks/run.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/joint_clock_blocks/check.py
uv run --no-project python -B experiments/joint_clock_blocks/summarize.py
uv run --no-project python -B verify.py
```

Writers refuse to overwrite finished results. The producer updates only its own
running index; completed bytes retain audit-pending status, with verification
recorded separately. `summarize.py` is a read-only reporter, not fit code.

| File | SHA-256 |
|---|---|
| `PROTOCOL.md` | `666ce3122bb588869403c292a16752146cf2d57f45b5972f143add1f5d1aa35c` |
| `engine.py` | `4c84fe15c66f1927b69fdd26db4c068852d7703a1abcac300a2ec8c8ad2212c5` |
| `inputs.py` | `8641596ed89268eebea8188bc279730d807fc5d120db7ada8ed33b527f9f307c` |
| `check.py` | `c67948c2644fae5a52fc214935ef4166d8133ac465faf6612c07595485c58fd6` |
| `run.py` | `62a0acf9ee99a41042c1a81932b10e059cb916defc870fcb0b81a7c761b328fc` |
| `worker.py` | `746908ff58627cc55f74a3b2d98514a13fc05e52aa73de98f615918dc63a8f3e` |
| `summarize.py` | `06684eff624a4887e89d8ebc2d742d5d0fdd4ee421a0ba38271ed4a1d01ff001` |
| `results/column_language_model.npz` | `108af03a7d89e00a56a766309204b36ce359660531e96a1124e8174e1178b35e` |
| `results/joint_clock_blocks_preflight.json` | `9547ef23ac06b3f97972d0a0fcc15e0cc201b28c34d8bd0f80b704310d2d589c` |
| `results/joint_clock_blocks.json` | `d56e45303c2573d59327733e6cc65dab092529b8f6733668125f423b063a1509` |
| `results/joint_clock_blocks_audit.json` | `38e80fe1c3893ca5176b683d062c739b31e2dc2c1f930ad7afd6d7196293e011` |

Code paths in this table are relative to `experiments/joint_clock_blocks/`.
The result/preflight indexes pin source/code/model dependencies and all 24
truth/input/fit artifacts. Each truth fixture stores exact raw/plain/key hashes;
each retained candidate's entire key/text bytes are bound by its fit archive
hash. Original N68/N69 reports and their failures/limitations remain unchanged.

The sole canonical corpus remains `data/corpus.json`, full 1,036 cells,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`,
loaded for integrity/shape only. Positions are zero-based, header-inclusive,
half-open intervals. No HTTP, Noita patterns, target likelihood/text/key fitting,
old executable dependency, OS change, commit or push is performed.

After the reviewed ledger-only manifest update, `verify.py` passes 14 tests,
24 hash-pinned files and 84 scoped ledger entries. This verifies the baseline,
not a decryption or revalidation of every historical report.

## Full-objective boundary

Observation: this frozen method fails on all four synthetic positives, including
both exact-LM plants. Deduction: none of its selected states is globally optimal
for its own fixed objective. Hypothesis, not established: a substantially new
coordinated inference method or independently justified construction information
might address the blind q/slot/phase/text ambiguity. N70 authorizes no retuned
method or target fit. It excludes no cipher/language family.

Actual mechanism/key: not recovered. Independently meaningful all-nine plaintext:
not established. Independently distinguishing solution validation: not achieved.
The full goal remains active; completion of this failed calibration is not
completion of the goal or a demonstrated overall research blocker.
