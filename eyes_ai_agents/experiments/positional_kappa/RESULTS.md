# N33 — positional Kappa does not distinguish homophonic clock from feedback

**Published counts reproduce exactly.** On the frozen English calibration,
the late-match statistic identifies8/8nonhomophonic shared-clock examples as
positional, but labels0/8homophonic shared-clock examples positional. All8of
the latter nevertheless have a literal shared q/Kand independently verified
source plaintext. Feedback examples also give low coincidence. Thus low late
coincidence alone does not distinguish these homophonic constructions.

This does not establish homophony, English, a shared clock, feedback, or a
historical Noita key. No Noita key/language fit or decryption occurred. N32's
failed gate and cap30scope remain untouched.

## Public claim and exact reproduction

Source: codewarrior0, *Noita Eye Glyphs: Analytical Overview*, `Kappa Test
(Positional)`, cached N15resource lines386–413. Its source URL is
https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/export?format=txt
and its pinned SHA256is
`8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36`.
This is a public analytical source, not authenticated authoring evidence.

The statistic counts equal raw labels at the same position in different
panels, once per unordered panel pair. No assumptions about plaintext
alignments are needed to reproduce it:

| Tail starts at | Pairwise comparisons | Matches | Rate per1000 | Both endpoints in N15mask |
|---:|---:|---:|---:|---:|
| 0 | 3,887 | 338 | 86.957 | 283 |
| 25 | 2,987 | 76 | 25.444 | 40 |
| 50 | 2,087 | 31 | 14.854 | 12 |

The source's integer rates86/25/14are rounded down, not different counts.
All9canonical panels/1,036cells are loaded from `data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based/header-inclusive/half-open. The report retains
per-column and all36panel-pair counts. The tails overlap and comparisons
share cells; they are not independent replications.

The source explicitly reasons that same plaintext at the same position always
gives the same ciphertext. That is correct for a deterministic injective
shared-position substitution. It is NOTa property of random homophonic
selection followed by the same positional alphabets. The audit identifies
this scope boundary; it does not falsify the source within its injective
assumption or turn its explicitly weak indication into a claimed exclusion.

**Threshold attribution:**39/1000is OURpreregistered midpoint formalization
of the source's66versus12reference rates. The source does not publish this
decision threshold or a formal classifier. Protocol wording about a
"published ... decision rule" is too strong if read literally; its bytes are
preserved, and no threshold/outcome was changed after evaluation. Calibration
results below apply to our stated formalization and the general lack of
identification from low coincidence, not a misattributed published algorithm.

## Homophonic collision and exact allocation

N29already established the population relation on a toy example. N33does not
claim it as a new theorem. With independent character probabilities p_a,
uniformly selected from m_a homophones, expanded-code collision is
`sum(p_a^2/m_a)`, not character collision `sum(p_a^2)`.

Use the existing pinned English *Adventures of Sherlock Holmes* resource,
Gutenberg1661. SHA256:
`922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
N06English+space normalization hash:
`e32fd5fc3bcae562c61d25041b7c89e6e2e71aab7b9e349ce178393a027a4f23`.
First70percent/376,126characters supply exact rational unigram frequencies.
Each character gets one code; extra codes go to maximum exact marginal
collision reduction, ties lowest character index. This separable decreasing-
gain allocation is independently verified by full dynamic programming and
64tiny exhaustive composition oracles.

| Population quantity under this resource model | Probability |
|---|---:|
| Character collision | 0.0807664343 |
| Optimally allocated83-code collision | 0.0127645860 |
| Optimally allocated82-code collision | 0.0129367897 |
| Uniform83-symbol reference | 0.0120481928 |

These are hypothetical population values under the specified independent
character/variant model, NOTexpected probabilities proven for Noita's
plaintext, actual dependent English positions, or its unknown encryption.
Real finite-source calibration is reported separately below.

## Frozen calibration:24known-key full-sized examples

Eight disjoint1,036character passages, at normalized offsets
`376126+5000+7000*i`, split into canonical panel lengths. No text/key/seed was
replaced. All offsets are outside the frequency-training prefix. Every first
cell participates; no synthetic header exception or Noita crib is used.

Modes:

1. **Injective clock:** h is the27character index;
   `c=q^-1((h-K[i])mod83)`, with shared qand synchronous K.
2. **Homophonic clock:** h is a uniformly chosen member of the character's
   fixed pool among83codes; the SAMEshared-clock operation is applied.
3. **Homophonic feedback:** h in1..82from fixed character pools;
   `q(c[i])=(q(c[i-1])+h)mod83`, previous position0at reset.

Feedback mechanically forbids doubles. For both clocks, codes are independently
sampled first, then each common phase is drawn among those avoiding the
at-most9previous-output conflicts. At least74phases always remain. This is
explicitly a conditional synthetic carrier, not an independently generated
historical-key prior. Crucially, same-index coincidences equal code
coincidences for EVERYshared phase schedule. A second independently sampled,
unconditioned schedule produces exactly the same statistic in all16clock
plants, despite having8–19raw doubles per example. No-double conditioning
therefore does not create the observed homophonic reduction.

True keys are supplied to verify exact source roundtrips, not recovered from
ciphertext. Independent physical-wheel decoding verifies all24examples and
every expanded code literally. Their exact input/code/raw/key hashes and all
keys are retained. Clock-injective plant6does not visit raw label16; this is
recorded, not replaced. All other plants visit every raw label. No full-alphabet
resampling was performed or required.

Late comparisons always number2,087:

| Plant | Injective clock matches | Homophonic clock matches | Homophonic feedback matches |
|---:|---:|---:|---:|
| 0 | 171 | 33 | 15 |
| 1 | 167 | 30 | 35 |
| 2 | 210 | 38 | 18 |
| 3 | 159 | 24 | 12 |
| 4 | 189 | 27 | 22 |
| 5 | 153 | 18 | 26 |
| 6 | 156 | 23 | 18 |
| 7 | 163 | 25 | 22 |

Our frozen39/1000midpoint classifies8/8injective examples as positional,
passing the >=7/8sensitivity gate. It classifies0/8homophonic clocks and
0/8feedbacks as positional. These are finite calibrated examples and an
algebraic ambiguity, not false-negative-rate estimates for all possible
ciphers/languages. No key recovery optimizer, restart or target fit exists.

## Structure-preserving conditional controls

2,048panel-local bijective label permutations preserve:

- Every within-panel equality/repetition pattern, including arbitrary overlaps.
- Exact labeled histograms separately in[0:25),[25:50),[50:end), hence all
  tested tail histograms; lengths/alphabet/no doubles.
- All534N15pinned context values, including known copies and isomorph windows.

Only unpinned labels with equal histogram triples exchange labels. Labels
appearing in a pinned context stay fixed throughout that panel, so MOREthan
534cells can be immobilized. The19late matches not both explicitly pinned
are not necessarily all independently variable. This prevents overstating
the controls' freedom or treating overlapping matches as fresh evidence.

Every control changes167–232cells and is not one global renaming. Late match
counts vary, so the registered nondegeneracy gate passes. Sixteen global
renamings leave all statistics exactly invariant and serve only as invariance
checks, not the statistical null.

Conditional late matches range24–45, mean32.728515625. Noita has31;516draws
are strictly lower and246tie. These are descriptive conditional sensitivities,
not discovery p-values, a cipher probability, a likelihood ratio, or evidence
selecting feedback. The observed low coincidence is compatible with these
controls, but that does not prove absence of a residual cipher signal.

## Audit and reproduction

Preflight64exact allocation oracles,64count/shared-clock identity fixtures,
two independent full-allocation DPs and all fixed resource lengths pass.
The independent checker imports no runner/generator/allocator. It normalizes
the source separately, counts by column histograms, verifies exact allocation
by DP, regenerates all24known keys/codes and2,048conditional controls, checks
physical-wheel source decoding, both phase schedules, every classifier decision,
all context/histogram/equality invariants and16global invariances. All checks
pass using Python3.13.11/standard library only.

```text
uv run --no-project python -B experiments/positional_kappa/test_engine.py
uv run --no-project python -B experiments/positional_kappa/run.py
uv run --no-project python -B experiments/positional_kappa/check.py
uv run --no-project python -B verify.py
```

The original runner refuses to overwrite its evaluated report. Its pending-
audit status string stays unchanged; the separate audit records validation.

- Result SHA256:
  `fcdcd46546d0102e1ed207679dffc6cd191dcaa49a0d09a1c114f050457460d8`.
- Independent audit SHA256:
  `f2b3d90bfc1855964e7b71113e7d6da85c337bd4fb0247d9281c0aaf2ace1939`.

After the reviewed ledgerN33addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/47scoped ledger entries. This verifies
baseline integrity, not the solving deliverables. N32's result/audit hashes
remain unchanged.

## Actual solving objective

| Required deliverable | Actual evidence/status |
|---|---|
| Complete historical mechanism/key decoding all9Noita panels | No Noita key fit/decode. Synthetic supplied keys are not recovered keys. NOT ACHIEVED. |
| Independently supported complete plaintext meaning | No Noita language/meaning established. NOT ACHIEVED. |
| Independent solution replay and distinguishing predictions | Statistic/mechanics audit only; clock/feedback remain ambiguous here. NOT ACHIEVED. |

Do not use positional Kappa alone to promote feedback or discard a shared-clock
homophonic construction. N33does not repair N32's prediction gate, validate an
arbitrary cap/window change, or support more unguided compatibility fitting.
The full solving goal remains active without an overall impossibility claim.
