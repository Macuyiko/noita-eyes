# N32 — compatible synthetic orderings, failed prediction gate

**No Noita or control fit was admitted.** All eight full-sized synthetic cases
reach zero training penalty, but only two pass the frozen >=31/34 dense-phase
held-out membership gate. None recovers the normalized planted q. The original
gate, first-zero stopping rule, keys and reports remain unchanged.

This is a successfully executed **failed capability gate**, not a cipher
exclusion, recovered historical key, plaintext lead or solution. N31's original
invalid conflict-budget experiment remains unchanged.

## Model and frozen method

Exactly the N30/N31 family: arbitrary shared83permutation q, arbitrary shared
synchronous K[i], `(q(c_panel[i])+K[i])mod83 in[0:30)`, all first symbols,
common position0, contiguous support. No header exception, panel phase,
realignment, crib or language score.

For each DISTINCT-label training column the shortest covering arc contains
`83-largest_circular_gap+1` positions. The objective sums the squared positive
excess above30. Zero is exactly equivalent to feasible phases for every
training column. Nonzero heuristic results would be UNKNOWN, not exclusions.

One training-only co-column spectral start, smoothing0.01, second/third
eigenvectors of the symmetric degree-normalized matrix. At most8restarts with
50,000explicit proposals each;85%adjacent circular swaps,15%uniform distinct
swaps;temperature10->0.01. Restart0is unperturbed; later starts use16seeded
adjacent swaps. Stop at the FIRSTzero, without selecting by suffix performance.
The120second safety is checked before restarts, not a hard in-kernel timeout.

After freezing q, select each phase by maximum distance to invalid phases,
ties lowest. Every suffix membership uses that frozen key. No new phase is
invented for positions without training data.

## Input, evaluation and recovery gates

Canonical `data/corpus.json` SHA-256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All1,036symbols/nine panels are loaded unchanged. Coordinates are zero-based,
header-inclusive, half-open. Fit the first floor(2*n/3)cells per panel,688total.
Of348suffix cells,131have a trained position and217are `UNIDENTIFIED_K`.
Only34of the131share a phase trained on at least5panels; these form the
preregistered prediction gate. The remaining97are still reported, not dropped.
Target exposure is retrospective, not a blind split.

Seed2026102731; eight fresh full-sized plants use base+200+i, random q,
independent uniform positions0..29, shared nonconstant Kwith jumps30..53.
All plants visit all83labels and have no raw doubles. Their source keys are
verified literally, never supplied to the fitter. Fit seeds are base+500+i.
Every plant must achieve zero training cost AND>=31/34dense predictions before
any target or matched-control fitting. No seed/text/key was replaced.

Preflight passed before full fitting and was rerun by the full runner:

- 64tiny n5oracles, all120keys each:7,680geometry/phase comparisons, including
  the impossible triangle that survives the earlier degree bound.
- 32n5/n7cycle plants recover the exact normalized qand frozen relative
  coordinate differences. This does not establish generic83key recovery.
- 100random geometry/phase comparisons and1,000random incident-cache swaps.
- Independent no-cache replay of100short search schedules.
- Explicit111-proposal exhaustion fixture, zero-proposal compatible start,
  and one-proposal early-success fixture.

Python3.13.11, NumPy2.5.4, Numba0.68.1. Proposal arrays use explicit NumPy
RandomState/MT19937, outside the compiled kernel. Their hashes, restart starts,
best/final keys, costs, acceptance/proposal counts and exact code/protocol/input
hashes are in the original report. No SAT/proof binding or old framework is used.

## Actual full-sized results

Every fit stops in restart0at its first zero. No later restart or alternate
compatible key was selected. All are below the50,000proposal restart limit.

| Plant | Starting cost | Proposals to zero | Dense support /34 | All trained-position support /131 | Gate |
|---:|---:|---:|---:|---:|---|
| 0 | 48 | 13,465 | 28 | 84 | FAIL |
| 1 | 116 | 14,234 | 31 | 98 | PASS |
| 2 | 75 | 18,396 | 29 | 89 | FAIL |
| 3 | 22 | 19,081 | 30 | 99 | FAIL |
| 4 | 112 | 16,787 | 29 | 99 | FAIL |
| 5 | 26 | 17,383 | 27 | 90 | FAIL |
| 6 | 194 | 15,756 | 31 | 99 | PASS |
| 7 | 46 | 17,683 | 28 | 100 | FAIL |

Total132,785full-fit proposals; per-fit measured wall time0.080–0.122seconds
after preflight compilation. These fast compatibility fits do not establish
recovery. None matches the exact normalized planted q. Every report retains
all348suffix cell coordinates/statuses;217per plant remain unidentified.

The all-eight gate fails, so target,16planned global-renaming controls and
language fits are all **zero**. Such controls preserve the equality/copy
structure and are exact family/objective invariances, not evidence-generating
nulls. No statistical rank or target signal exists here.

## Independent audit

`check.py` imports no optimizer/fitter. It independently builds physical deque
windows, enumerates phases, and computes arc cost by possible starts rather
than largest gaps. It verifies spectral matrix hashes/eigen residuals/ranks,
all restart start/best/final keys and costs, regenerated proposal schedules and
explicit count limits, every plant/source key, all frozen phase centers and
every suffix cell/category, the failed gate and absence of target/control fits.
All checks pass.

The checker replays all small-case fits and100short schedules without the
cache; it does NOTreplay every full-sized Metropolis trajectory. Count
enforcement is also supported by inspection of the bounded kernel loop and
explicit exhaustion/early-stop fixtures. Unlike N31, this is not an unchecked
native conflict-budget flag. The audit's scope is compatibility and protocol
execution, not historical key/plaintext identification.

## Post-evaluation oracle diagnosis — no refits

`diagnose.py` is explicitly POST-evaluation. It performs no optimizer call,
Noita/control evaluation, seed change, gate repair or new fitted-key selection.
It asks how the same center-of-feasible-phase rule behaves if the TRUEplanted
qis supplied, then enumerates every single adjacent swap of that true q.

| Plant | True q + true K dense /34 | True q + frozen-center K dense /34 | Single adjacent swaps of true q still compatible /83 |
|---:|---:|---:|---:|
| 0 | 34 | 30 | 75 |
| 1 | 34 | 34 | 73 |
| 2 | 34 | 31 | 69 |
| 3 | 34 | 30 | 77 |
| 4 | 34 | 34 | 73 |
| 5 | 34 | 32 | 75 |
| 6 | 34 | 33 | 69 |
| 7 | 34 | 31 | 74 |

Even the true qdoes not guarantee the registered prediction threshold with
these phases: plants0and3still miss it. This is NOTpermission to lower the
gate or use true phases. It identifies a limitation of a deterministic
point-phase estimate from finite support samples. Separately,69–77single
adjacent changes to each true qremain compatible with all688training cells,
demonstrating actual local non-identification, not just optimizer failure.
These nearby witnesses are correlated; no factorial/global key count or
independent-replication claim follows. Their exact hashes are recorded.
`check_diagnostic.py` separately verifies all664swap outcomes using physical
phase-table enumeration (not arc cost), both oracle suffix calculations and
the diagnostic's input/code hashes. It passes without importing a fitter.

The result argues against spending more compatibility-search budget or
retuning starts/temperatures to call a structural fit a recovered key. Further
work needs independently justified information or an expressly new recovery
question, not a retroactive success label for this failed gate.

## Evidence and commands

```text
uv run --no-project --with numpy --with numba python -B experiments/circular_seriation/test_engine.py
uv run --no-project --with numpy --with numba python -B experiments/circular_seriation/run.py
uv run --no-project --with numpy python -B experiments/circular_seriation/check.py
uv run --no-project --with numpy python -B experiments/circular_seriation/diagnose.py
uv run --no-project --with numpy python -B experiments/circular_seriation/check_diagnostic.py
uv run --no-project python -B verify.py
```

The run and diagnostic writers refuse to overwrite original outcomes.

- Original result SHA-256:
  `3029e30948fd55408ced79014afa03a11759c92ea636a92135bedfe4ce3a67f6`.
- Independent audit SHA-256:
  `58bfefda2dd69964cfe72de2f2163199c4e64522e63ad63341a562876145594a`.
- Post-evaluation diagnostic SHA-256:
  `63ba6f3043569fdc7bddfaf645ff322061b0f9af13a271f90f831aa1e6ccc595`.
- Separate diagnostic audit SHA-256:
  `f91e7824f253c6e26d84fab808629d4305d6b29fdbf8948b16214984be3ff42a`.

N31's original result/semantic-audit/budget-audit hashes still match exactly.
After the reviewed ledgerN32addition and ledger-only manifest update,
`verify.py` passes14tests/24hash-pinned files/46scoped ledger entries. This
checks baseline integrity, not decryption or historical provenance.

## Full objective audit

| Required deliverable | Evidence/status |
|---|---|
| Historical mechanism/key decoding all9panels without fitted exceptions | No Noita fit or decode; synthetic compatibility is insufficient. NOT ACHIEVED. |
| Independently supported complete meaning | No meaningful plaintext or established language. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Synthetic compatibility checks pass but prediction gate fails. No solution validation. NOT ACHIEVED. |

The full solve goal remains active. There is no overall impossibility/blocker
claim and no exclusion of the arbitrary shared-keystream cipher family.
