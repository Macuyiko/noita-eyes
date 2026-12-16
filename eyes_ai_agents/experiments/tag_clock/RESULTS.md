# N75 — calibrated tag-wheel recovery, no meaningful Noita result

**All four recovery calibrations pass; the fixed Noita test is unsuccessful.**
The selected Noita output is incoherent across all nine panels, beats only
10 of 16 matched controls on the frozen suffix objective and loses to a
constant-letter baseline. The standalone artifact audit passes. Neither that
audit nor exact conditioned replay identifies a historical key or plaintext.
No tag/state cipher family is excluded.

## Frozen hypothesis and evaluation boundary

`PROTOCOL.md` was written before transformation/fitting. One rule only:

```text
tag = x // 25; payload = x % 25
H_0 = 0, shared reset in every panel
code_t = (payload_t + H_t) % 25
letter_t = F(code_t), shared bijection F over 25 slots
H_(t+1) = (H_t + tag_t) % 25
alphabet = abcdefghiklmnopqrstuvwxyz   (J -> I; A retained)
```

The current tag advances the NEXT cell's state. All first cells are ordinary.
No alternative sign, update timing, alphabet, header treatment, per-panel reset,
seed family or extra fit was evaluated to rescue this result. The community
tag/payload suggestion motivates this hypothesis; N72/N74 establish neither
this rule nor an Eyes key-generation pipeline, missing A or shuffle instruction.

The encoder chooses uniformly among legal tags 0/1/2, plus 3 only if payload<=7,
excluding the previous raw symbol. Given public tags, replay is conditioned
compatibility, not blind key recovery or authentication of carrier generation.

Only the 688 prefix codes, fixed language weights and seeds reach each worker.
Each fit uses eight restarts of 250,000 distinct-slot swaps. The highest prefix
objective selects a key before the 348 suffix cells are evaluated. Prefix-unseen
slots stay UNKNOWN even if a full permutation supplies an entry. The fixed
objective combines an order-3 English Markov score with a monogram KL penalty;
training is the first70% of pinned, J->I-folded Holmes. No cross-panel or
cross-partition fourgrams. The full corpus has already been inspected:
this is retrospective validation, not an untouched historical holdout.

## Four recovery calibrations and independent admission

Fresh domain-separated keys/carriers encode canonical-length messages from
Holmes's reserved final20% (offsets0/3000) and Frankenstein (240000/250000).
The books were previously exposed; these are not new-author generalization
tests. Each gets the same full 2million-proposal fitting budget.

| Plant | Correct prefix /688 | Correct suffix /348 | Suffix UNKNOWN | Wrong known suffix | Constant correct prefix/suffix | Gate |
|---|---:|---:|---:|---:|---|---|
| 0 Holmes | 686 | 347 | 1 | 0 | 86 /40 | PASS |
| 1 Holmes | 688 | 347 | 1 | 0 | 82 /46 | PASS |
| 2 Frankenstein | 688 | 347 | 1 | 0 | 102 /49 | PASS |
| 3 Frankenstein | 688 | 347 | 1 | 0 | 104 /42 | PASS |

Every plant exceeds the frozen90% gate on BOTH partitions and beats its
constant-most-common-truth-letter accuracy baseline on both. Every conditioned
roundtrip replays all1,036 cells. All four finish; none is replaced or retuned.
The immutable calibration index is audited in a separate process BEFORE any
Noita/control worker input is created. All four gates pass that audit.

Post-fit reporting shows selected key agreement of23/25 slots for plant0 and
25/25 for plants1–3. Agreement on prefix-observed slots is23/24,24/24,24/24,24/24.
The respective unseen slots are8,6,12,14. These reports do not change predictions:
all four corresponding suffix characters remain UNKNOWN. Plant0 is not exact
key recovery; incidental full-permutation agreement in the others does not
authorize relaxing the registered UNKNOWN policy or prove key uniqueness.

## Actual Noita and matched controls

After admission, one actual fit and the same16 pinned N44 raw-count/context/
copy-preserving controls receive identical budgets and prefix-only selection.
All17 datasets observe all25 slots in their prefixes, so the registered suffix
comparison is available, with all348 suffix characters and321 fourgrams scored.

| Frozen actual quantity | Value |
|---|---:|
| Selected restart | 0 |
| Prefix objective | -3578.698683462414 |
| Suffix Markov term | -1911.6153028756773 |
| Suffix monogram term | -222.07422843710899 |
| Suffix total | -2133.689531312786 |
| Suffix per character | -6.131291756645937 |
| Controls scoring lower /16 | 10 |
| Controls scoring higher /16 | 6 |
| Best constant suffix | repeated `i`: -1586.3603013228915 |

Higher is better. The actual fit fails both specificity comparisons required
for a lead: it does not beat all controls and does not beat all constants.
These are descriptive rankings, not an independent-replication p-value.
The degenerate constant's favorable score is a limitation of this fixed language
objective, not a proposed plaintext. No Noita accuracy is measurable without
established plaintext. No score, key or gate is changed after evaluation.

The selected candidate permutation, slot0..24 to alphabet index0..24, is:

```text
[14,21,0,17,18,19,4,6,7,16,3,8,24,10,5,1,20,13,12,2,11,9,23,22,15]
```

Its canonical-JSON SHA256 is
`f5f23bffea5433fe65b6b3faea33988df82db0bd3a6b621e264373c9e3c33903`.
This is a fitted candidate, NOT an identified historical key. Exact replay with
the observed tags establishes compatibility only. All nine complete frozen
outputs were inspected; none is supported meaningful plaintext:

```text
E1 pnraomgfdyurguadagfatevaurfpqczdvenryinokcqcywowqtsffhzactyfgabmpwkondxggaqwihpsvimeqtvomhhvzzdkysr
W1 ucdsnkhbixedhesishbsugoseroirbhezzfniuziblnlvmimnxcaiekafviucxoclteqfhxspcywuaqmgtkptwzgmiszvpopopwykke
E2 iohwvcelrkthetwrwelwsubwtyedchanlupdmpsvekqnrlmklrpwkfyuhazockggullrauqlpleakfoshbaomtfopmqkdheroflefbutifpqmlaftqhoyc
W2 wcdtelurkvgwcomagpefananuindyancipqsepubwhsryifaeboobyexicipfnhfyapszhnlkcsszxdhadutlosprdagkiwfhipzic
E3 lnrsuzzmvsofsmbkzeclskagcsntweqneyffsdwdedlibmhtfwhrvyuvlycrsldfvculmmtimpecnlsowdaqmlqxgprpgdtwdwuxtbaxdzxioixlwherkppaiigcmuqhgssthzxyl
W3 rohatighyqflgiexutupydogzcmckhydnothozfqyivzzwkgmngbuhypvmlqhiwqfzlrnblietdlbtvdnimyqdmgypnohdubgcpfdvqvzsvkcdqrzvglsnmaquux
E4 aohatiicbabnquqddyupoxnlactsrfvknogckmkseybcktruzmwzipzbawbxasprmgvokawskrcwybvwqulxegxqgswlrghbtaoifaehuberihpgemqdmvd
W4 acdtellkotomwgwzzqgachkutpdxfmngfthourvpizwwwoykkyvizlyyfmqoudigurarkmbsytzidnphvppdrmdsqwcqbfcfkmtvvleqlczaffuaklnoiiey
E5 hohatiicbabnquqddyupotnennsalboybvacyvvxwpzqxvluvhsvyqxyqlmstotacuisdofnbhdetnvtfnbkrmfrvimpzzpubbegoaqvrrrkdwbktk
```

## Preserved preflight failure and explicit resolution

The original preflight exits1 on a short-run replay assertion; no full fit has
run at that point. Its error, dependency hashes and all six exact original
source files remain in `results/tag_clock_preflight_failure.json` and
`preflight_original/`. The diagnostic replays all32 short restart cases.
Only fixture7/restart0 differs: best-step64 in the compiled fitter versus0
in the original checker. All32 best/final keys, acceptances, schedule checksums
and literal best/final objectives agree.

The checker grouped its monogram sum before adding it, while the compiled
objective adds each term serially. Floating-point summation order changed a
strict-best timestamp by an approximately-ULP difference. The explicit
`preflight_resolution.json` changes ONLY the checker replay's summation order
and history/logging bindings. Cipher, fitter, fixtures, seeds, budgets, selection
rule and recovery gates stay unchanged. The original preflight remains failed;
a subsequent run of the same checks passes before full fitting starts.

A later optional read-only diagnostic invoked through a PowerShell here-string
piped to `uv ... python -B -` exits1 in `uv-wrapper.ps1` with an invalid `name`
argument, before Python runs. Its diagnostics are instead obtained by the
separate file-based `summarize.py`, exit0. No fit/audit is rerun or overwritten
to repair that reporting invocation. The reporter is not a pinned fitter
dependency; its later additions only report saved key agreement, constants and
acceptance totals.

## Completed budget and audit scope

All21 fits /168 restarts /42million proposals /42,000 checkpoints finish;
1,013,969 swaps are accepted. No timeout, extra restart, replacement positive
or suffix-based key reselection occurs. Worker-plus-check time is170.694552s;
this is not total wall time including preflight and standalone audits.
Fit artifacts total1,267,216bytes; worker inputs54,859,285bytes; fixtures30,867bytes.
No HTTP request, external old-code execution, commit or push is made.

Preflight independently checks128 full25/83 mechanics fixtures,128 small cache/
delta/commit-restore fixtures, all120 keys on each of32 alphabet5 score fixtures,
16 two-restart scalar short-run replays, and eight real damaged artifacts.
Source normalization and all390,625 language weights are separately rebuilt.
The standalone final checker imports neither fitter nor producer. It checks
sources/model, all prefix-only inputs/seeds/budgets, retained and checkpoint
keys/literal scores, selection, calibration admission, control regeneration,
causal states/codes, prediction masks, recovery accuracy and conditioned replay.

The audit passes this scope, NOT every rejected full-run proposal, every full
accept/reject decision, global optimality, historical authorship or semantics.
The64-bit schedule checksum is not a cryptographic full-run replay proof.
The independent implementation is by the same agent, not a human replication.
The immutable result index retains its original audit-pending status; the
separate final audit is authoritative about the completed audit, not a rewrite.

## Commands and exact bindings

```text
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/tag_clock/run.py --preflight
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/tag_clock/diagnose_short.py
# Explicit checker-only resolution, then identical preflight command above.
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/tag_clock/run.py
# Runner invokes check.py --calibration before target/control input creation.
uv run --no-project --with numpy==2.5.4 python -B experiments/tag_clock/check.py
uv run --no-project python -B experiments/tag_clock/summarize.py
uv run --no-project python -B verify.py
```

The first original preflight command fails; the explicit subsequent run passes.
Completed audit writers refuse overwrites. Full-fit code and input bindings
are unchanged after fitting; the result index binds exact fixture/input/fit
hashes for every dataset and source/library/native-module dependencies.

| Artifact | SHA256 |
|---|---|
| `PROTOCOL.md` | `099c6fe34149eaec6d02ba248e869b9fc0bca74451600ac72f413632038aa2fe` |
| `engine.py` | `b2ca7c7e04ecd45c0b2dc63f7602ff27d9c6cb6b23f8ab6a8ae4cadb2dba6e35` |
| `inputs.py` | `82c8d964d718d18473a2f90d15d97f7327a112a7305fcb69d23e050ea7ececff` |
| `worker.py` | `4813aa14d81f3d0bc4285ef6ce7a4f7941859f55e11b24e8bfe52cb1f381ded7` |
| `check.py` | `cd7b7a2dd0bf37d4dcffe314fea5669b99d542d30dedc0ecd8f835c3e63f089a` |
| `run.py` | `81992fe3f7068fec85f957c472ab6670a9d039f1804401fe0080c5411dd6761b` |
| `summarize.py` (final read-only reporter) | `8c4671c09a3aa27f3ae43ed60f1610ac04573244bc784ffba1cee8f01372f501` |
| `preflight_resolution.json` | `4433c902197a67ed7efc09497a9296dde04d7e3350bed9e31f94f92a7842210b` |
| `results/tag_clock_preflight_failure.json` | `e9dca7d04ebe89677ee5f673d14729c70aeec223702349dc2f2b0606aca0453b` |
| `results/tag_clock_short_replay_diagnostic.json` | `49841753aaa0c8c84093496e7c4c713480f65eee26eebd4676f8359e497c5690` |
| `results/tag_clock_preflight.json` | `ef194bc55c04d6851c3e578eabfdd51ffeabcf2d1043e9f067d197f044556c4f` |
| `results/tag_clock_model.npz` | `7511f27479e82714947b95e78ce21792bae13b19d462a364dc74f0762992b2de` |
| `results/tag_clock_calibration.json` | `546c750330065f18aa15ee8d4fc379f0f2ec3d9e5989e4b0efc2a12d4ff5bab7` |
| `results/tag_clock_calibration_audit.json` | `43b118a5cf6fe3e7fcb0626fd755150261510574d2cea31afb3f91c7287e6377` |
| `results/tag_clock.json` | `3f7aeca966fed942f3428781505b72825aa85421861d3717d9a9ac9a98476b6b` |
| `results/tag_clock_audit.json` | `cdfeb8b066efcae553d78e82a4116d1c3137026f39d157d74d777e87e59c1d2b` |

Unprefixed paths in this table are relative to `experiments/tag_clock/`.
Pinned source bytes: Holmes
`922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`;
Frankenstein
`2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
Original26 and folded25 normalization hashes are stored in the preflight.
The sole analysis corpus is the full1,036-cell `data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All cipher positions are zero-based, header-inclusive, half-open. Source offsets,
slot labels and key indices are explicitly separate coordinates.

## Remaining objective

This finishes N75, not the puzzle. It supplies a successful limited recovery
calibration and an unsuccessful actual application of ONE fixed rule. It does
not exclude all keys, languages, tag-dependent rules or stateful ciphers.
N31's invalidity, prior recovery failures/UNKNOWNs and N72–N74's source/metric
limitations remain unchanged. No rescue variants or extra seeds are authorized
by this failure. Full historical mechanism/key, independently meaningful
all-nine plaintext and distinguishing validation remain unfinished.

After reviewing the N75 ledger append and changing only the ledger's manifest
hash, `uv run --no-project python -B verify.py` passes14 tests,24 pinned files
and89 scoped ledger entries. This verifies the baseline, not a decryption or
all historical research reports.
