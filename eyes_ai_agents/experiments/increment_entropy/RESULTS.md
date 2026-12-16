# N36 — increment-entropy search fails full-key recovery

**All eight full-sized synthetic cases fail the frozen capability gate.**
Selected qmatches only2–5of83normalized positions (two positions are fixed by
the gauge), and its training increments use67–72values instead of the true
23–26. No Noita, translation, language or control optimization occurred.

The independent audit passes, verifying the implementation/results rather
than recovering a key. These failures do NOTexclude the autokey family,
English, the supplied true keys, or other recovery algorithms. N23/N24remain
unchanged; no seeds, temperatures, penalties or gates were retuned.

## Exact model and new method

Same deterministic-increment family as N24's English-letter case:

```text
d_i=(q(c_i)-q(previous_raw))mod83=s(plaintext_i)
```

q is a shared83permutation. Reset previous raw label0per panel, include every
first symbol. Each of26English letters has ONEdistinct increment1..82. No
homophony, header exception, alignment/equal-plaintext assumption, panel phase
or language fit. Nonzero increments mechanically forbid adjacent raw doubles.
The model/language are hypotheses, not established Noita facts.

Normalize q(0)=0,q(1)=1by affine gauge. The new q-ONLYobjective maximizes
`sum_d n_d*log(n_d)`for the decoded training-increment histogram, equivalently
minimizing empirical entropy. It uses no plaintext, letter map or Markov model.
It does NOThard-enforce the26increment cap; the cap remains a validity/recovery
gate afterward. A returned permutation using more than26training increments
is NOTa compatible key for the stated26character deterministic model.

The score can be computed from weighted raw directed edges. A swap changes
only incident edge codes/counts. The implementation re-sums fixed k*log(k)
terms in ascending bin order to avoid cumulative floating-score drift. This
is a histogram search, not a rerun of CP-SATor an expanded N23PTbudget.

## Data, frozen selection and budget

Canonical `data/corpus.json` remains the sole Noita analysis corpus, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All1,036symbols/nine panel lengths are loaded/checked unchanged, but NOTfitted.
Coordinates are zero-based/header-inclusive/half-open. Synthetic keys fit688
first-two-thirds cells, including reset edges. Only afterward are348suffix
increments evaluated. Suffix decoding retains the real previous raw symbol
across the cut; it does not invent a new reset at a suffix boundary.

Eight fresh disjoint1,036character English-letter passages at normalized
offsets`302023+75000+5000*i`, outside the first70percent frequency-training
prefix and outside N34's passages. Cached Gutenberg1661source hash:
`922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
Normalized letters hash:
`3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.
The normalizer/source is reused, not a language scorer. No text/key/seed was
replaced and no carrier retries occurred. Every plant visits all83raw labels
in BOTHfull data and its training prefix, so no missing-q-label explanation
is needed for these failures.

Seed2026102836; plant keys base+100+i, fits base+500+i, restart seeds+1000*r.
Each fit uses8fresh uniformly random gauge-fixed starts x250,000distinct raw-
label swaps, temperature10->0.05. All64restarts finish:16,000,000explicit
full-fit proposals total, no UNKNOWN/timeout. Per-fit wall times0.703–0.954s
after preflight compilation. The600second safety checks only before restarts,
not as a hard in-kernel deadline. Schedules, start/best/final q, scores,
acceptance/proposal counts, exact input/key/code hashes and versions are retained.

Select highest TRAININGscore, ties earliest restart. True q/increments/plaintext
are never supplied to the fitter, which receives only prefix raw rows, n, seed
and fixed budgets. True-versus-selected diagnostics use frozen keys afterward.

## Actual recovery results

Each plant must recover the exact normalized83key, have<=26training increments,
and predict>=90%suffix membership in its frozen prefix support. All fail the
first TWOconditions. High membership in a wide support set is not letter/key
accuracy, which is why the cap/exact-key gates cannot be dropped.

| Plant | qpositions matching /83 | True training support | Fitted support | Supported suffix /348 | Gate |
|---:|---:|---:|---:|---:|---|
| 0 | 3 | 23 | 72 | 334 | FAIL |
| 1 | 3 | 24 | 71 | 332 | FAIL |
| 2 | 5 | 26 | 67 | 307 | FAIL |
| 3 | 3 | 24 | 69 | 315 | FAIL |
| 4 | 3 | 25 | 67 | 308 | FAIL |
| 5 | 4 | 23 | 67 | 308 | FAIL |
| 6 | 3 | 24 | 68 | 327 | FAIL |
| 7 | 2 | 24 | 68 | 305 | FAIL |

The two matching anchors q0/q1are enforced, so only0–3unanchored coordinates
match. No statistical chance/rank/p-value claim follows from these eight cases.
All true keys give348/348suffix membership in their true frozen prefix support.
The selected keys'87.64–95.98%membership is NOTplaintext recovery: supports
67–72cover most of the82possible nonzero increments.

## Preregistered no-refit oracle diagnosis

The known true keys score HIGHERthan the selected keys on BOTHsplits:

| Plant | True-minus-selected training score | True-minus-selected suffix score |
|---:|---:|---:|
| 0 | 686.193 | 463.697 |
| 1 | 685.740 | 454.457 |
| 2 | 716.001 | 500.026 |
| 3 | 647.045 | 437.794 |
| 4 | 704.991 | 480.823 |
| 5 | 677.736 | 480.066 |
| 6 | 649.064 | 468.532 |
| 7 | 648.373 | 465.284 |

This proves the selected qare not even global maxima of the stated objective:
an available true feasible key has a strictly better value. It diagnoses failure
to reach those keys under this search. It does NOTprove the true keys are unique
or globally optimal, or that entropy alone identifies the cipher. The oracle
was not used for new starts, candidate selection, tuning or suffix-selected repair.

## Tests, controls and independent audit

Preflight passed BEFOREfull fits:

- 64n5tiny graphs, all6normalized qeach:384histogram/oracle checks. Every
  valid tiny optimization matches the exhaustive maximum at3x1,000proposals.
  Exact integer products`prod(n_d**n_d)`rank the tiny entropy values.
- One explicit reset self-loop is correctly rejected ONLYfor the nonzero-
  increment model; a complete directed n5walk has minimum support4and cannot
  meet cap2. Across64cases,24are impossible at their named tiny support caps;
  this is NOTan exclusion of any full-size data/cipher.
- 1,000accepted/rejected swap states match independent literal wheel decoding,
  complete histogram recomputation and scores; trace/key/count hashes agree.
- 32short independent Metropolis replays and an explicit3x37=111proposal
  exhaustion fixture pass. No preflight failure/repair occurred in N36.

16global raw renamings FIXINGreset0for each plant:128full mechanical replays
and affine code-rescaling/entropy invariances pass. All raw equality/copy/no-
double structure is preserved, including first cells. These are invariance
checks, not informative statistical nulls. No matched negative fits or target
signal was claimed in this synthetic-only capability experiment. N34's unseen-
prefix/control-support issue is not silently inherited here.

The checker imports no fitter/optimizer. It independently normalizes source
bytes, regenerates all plants, checks physical wheel decoding, gauges and128
invariances, literal histogram/scalar scores for every restart key, schedule
hashes/count limits, training-only selection, both split statistics/oracle gaps,
coverage and all admission decisions. It replays the short/tiny schedules,
not all16million full-sized proposals. It passes without claiming heuristic
optimality or cipher identification.

## Reproduce and evidence

```text
uv run --no-project --with numpy --with numba python -B experiments/increment_entropy/test_engine.py
uv run --no-project --with numpy --with numba python -B experiments/increment_entropy/run.py
uv run --no-project --with numpy python -B experiments/increment_entropy/check.py
uv run --no-project python -B verify.py
```

Python3.13.11, NumPy2.5.4, Numba0.68.1. The runner refuses to overwrite its
original evaluated file. Its pending-audit status stays unchanged; the separate
audit records completion.

- Result SHA256:
  `b7c1b09f3cdd955b1fd930dc3e694386560c4d796db98db5e5814435757aaf4c`.
- Independent audit SHA256:
  `9bcebb1544ae99f9fdb0dbc59baa42a171ae8abb06a9ac07e17ec49eb22d4afa`.

After the reviewed ledgerN36addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/50scoped ledger entries. Canonical
input and N24/N35results remain unchanged. Baseline integrity is not recovery.

## Full solve audit and next boundary

| Required deliverable | Actual evidence/status |
|---|---|
| Historical mechanism/key decoding all9Noita panels | No Noita fitting; structural recovery fails all8known keys. NOT ACHIEVED. |
| Independently supported meaningful full plaintext | No Noita text/language recovered. NOT ACHIEVED. |
| Independent solution replay and distinguishing prediction | Synthetic mechanics/audit pass, full recovery gate fails. NOT ACHIEVED. |

The all-eight capability gate fails, so translation/Noita/control optimization
remains unauthorized. Even a pass would require a separate calibrated translation
and informative-control protocol. No extra entropy weights, temperature/seed/
restart changes, support penalties or new resources were tried after evaluation.
Further work needs a substantively new recovery method or construction prior,
not more budget for this failed local search. The full goal remains active;
no overall research impossibility/blocker is asserted.
