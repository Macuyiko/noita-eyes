# N161: ordering-free phase score has a strict planted-key counterexample

**The proposed phase objective fails its first fresh recovery gate.** A wrong
offset vector scores6268 while the true vector scores5835 on exactly the same688
prefix cells. These scores are independently recomputed. No proof that the
heuristic optimizer found its global maximum is needed to show that the true
vector is not a maximizer. This falsifies this surrogate as a guaranteed exact
phase selector on these generated data; it does not exclude the progressive
cipher family or all coincidence-based inference. No actual Eyes fit was run.

## Frozen model and result

The hypothesis remains c_m[t]=C[(p_m[t]+beta_m+t)%83] with arbitrary shared C and
supportS<=37. For each panel pair and time difference delta=u-t modulo83, count
equal-symbol hitsH and opportunitiesN. Score a phase vector by summing83H-N at
delta=beta_m-beta_n. This depends only on ciphertext equalities, not numeric
label order. It is a proposed statistic, not a proved likelihood.

First generated source hasK26; no key, output or coverage conditioning/retries.
The original and its exact global relabelling both return:

| Quantity | Selected offsets | True offsets |
|---|---|---|
| beta in panel order E1,W1,E2,W2,E3,W3,E4,W4,E5 | 0,37,7,50,7,47,9,4,37 | 0,0,7,50,7,47,18,41,0 |
| Prefix aligned equal-symbol hits | 106 | 101 |
| Prefix opportunities | 2530 | 2548 |
| Prefix83H-N | 6268 | 5835 |
| Frozen suffix hits/opportunities | 13/638 | 16/572 |
| Frozen suffix83H-N | 441 | 756 |

Five coordinates match, including the fixed anchor; four of eight unknown
offsets are wrong. The suffix comparison is descriptive with original time
coordinates retained, not reset clocks, a new search, or an independent pvalue.
The planted truth is evaluated only after both fit artifacts were frozen.

Each worker completed64starts*16sweeps*28pairblocks=28672blocks, enumerating
197521408 phase-pair grid cells. Fit times2.4228152/2.3806666seconds; no600s cap.
All profiles/traces/selected vectors are identical under global raw relabelling,
as the equality-only algorithm requires. This is an exact invariance check, not
two independent failures/negative controls. A post-fit diagnostic over the64
final vectors finds38 distinct vectors, none true; the nearest still has four
wrong offsets. This was not used to alter the frozen selection rule or gate.
Remaining six generated cases remain unrun, actualfits0. No q/S/letter recovery.

## Independent checks

The checker imports no NumPy or fitter. It builds hits from equal-label position
buckets and opportunities from residue-count convolution, independently of the
producer's all-position-pair loop. It replays every chosen pair grid and move,
tie rule, RNG initial state and final selection. Exact repeated-state reuse
reduces57344 recorded blocks to2768 distinct scalar grids; both datasets' full
weight arrays and traces are verified identical. The total recorded grid-cell
count is395042816, not that many separately recomputed independent grids.

Sixteen tiny tests independently check400 literal grid cells and400 exhaustive
global candidates for complete-period supplied-key plants, all recovering their
unique small phase vector. These are mechanical fixtures, not full83-size blind
recovery. All8 full sources/keys/RNG draws/conjugacies and8288 physical-wheel
cells are independently regenerated. Three damaged actual weight/key/grid-hash
artifacts are rejected. This establishes the score counterexample, not a global
model minimum or historical algorithm. The source generator's deliberate
no-repeat carrier rule remains explicit; no independent-code assumption is
silently substituted for it.

Input, code, true/selected vector and source hashes are in sources.json,
worker artifacts and audit.json. Source SHA256:
`0dbf60abeb30c1210adc5f5eb3d11c23024afb020424acafe8528a9eb34f4796`.
Engine SHA256:
`4c5102dd8f25cf7d6f9509bc62c64709bba4eef0b756a138ba67bae2305e84af`.
Full1036 data/corpus.json unchanged, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions zero-based/header-inclusive/half-open; prefixes688 and suffix348 are
synthetic here. All actual target data was previously exposed. No target key,
plaintext, language, meaning, model exclusion or solution established.

Preparation used `uv run --no-project --with numpy --with scipy python -X utf8
-B experiments/progressive_phase_signal/prepare.py`; each worker used NumPy only;
check.py used stdlib-only uv Python with the same flags. All completed terminal
exit0. No live jobs, timeouts or post-evaluation engine/protocol changes. The
arithmetic product in the protocol was clarified before source generation/fit.
