# N156: arbitrary-order previous-output omission recovery failed

The first original/conjugate calibration pair fails. Both fits completed16
million attempts; remaining14fits stay unrun and no actual Eyes fit occurred.
This is failure to recover the tested model, not an omission-cipher or language
exclusion. N26's fixed-numeric result remains unchanged.

| Case | Correct training characters /688 | Correct suffix characters /348 | Recovery gate |
|---|---:|---:|---|
| Original |40(5.81%)|18(5.17%)|Failed|
| Globally renamed conjugate |55(7.99%)|43(12.36%)|Failed|

The broader model restores one arbitrary shared83symbol order at each step and
deletes only the previous output. First symbols use the full order. The emitted
rank decodes through a shared83entry homophonic character map. This operation
guarantees no adjacent raw repeats for any legal rank sequence, without the
support-only clock property excluded by N155. That structural compatibility
alone does not identify a Noita mechanism.

The fitter jointly changes the ordering and character map, including coupled
card/neighboring-map swaps, under the frozen N06character-Markov/monogram score.
It receives688prefixes and fixed score tables only. Fresh order/map/carrier keys
were generated on previously exposed N145language passages; these are not fresh
plaintexts or an untouched historical holdout. All8original passages and8renamed
cases were prepared before fitting, with no replacement, carrier retries,
coverage conditioning or output rejection. First pair has all83raw labels in
both prefix and full data, and all82usable rankcodes observed. Missing raw
coverage does not explain the failed character recovery. True map entry82is
unused by these plants; mechanics separately test legal first-code82.

All16restarts perfit completed, total32million attempts, in21.0126274 and
21.4161501fitting seconds. No600s between-restart safety bound was reached;
that check was never a hard native deadline. The frozen highest-training-score
profiles are original0/conjugate7. Known true-key scoring AFTERfreeze gives
training-1005.235 versus selected-1910.372/-1936.118, and suffix-469.707 versus
selected-1708.563/-1698.565. This post-evaluation diagnostic changes no key or
selection: the search missed known much-better parameters. It does not prove
the true key is unique or globally best under the language score.

Independent auditing uses physical list deletion and the separate N06Counter
scorer, importing no fitter/native optimizer. It checks all32saved restart
keys/scores/training selection/frozen decoding/constants/gates, all16source
datasets(16576cells),64full mechanical fixtures(66304cells),10536exhaustive tiny
codewords and512native proposed/current trace steps. The trace has131accepted
and381rejected attempts across all four proposal classes; every candidate delta,
Metropolis decision and resulting score is independently checked. Three damaged
key-with-updated-hash, score and input-layout artifacts are rejected. This is not
a replay of every32millionattempt or a global optimization proof. The conjugate
is an equivalent source, not an independent statistical negative/replication.

Preparation first failed before fitting because Numba rejects float(bool) in
trace logging. Only that trace serialization was replaced with an equivalent
conditional. The auditor reconstructs the exact pre-fix engine hash; no model,
acceptance decision, source or optimizer parameter changed. RUN_STATE.md records
the failure and completed sessions. RuntimeNumPy2.5.4/Numba0.68.1; all exact
resource/input/model/code/key hashes are in sources/fit/audit artifacts.

Soleactualdata/corpus.json/full1036 remains unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only its complete names/lengths/hash define calibration shape; no fixture is
substituted as actual data. Positions zero-based/header-inclusive/half-open;
prefix[0:floor(2*n/3)),suffix[cut:n), prior raw output crosses scoring boundaries.
No historical mechanism, key, plaintext, language, meaning or solution is established.
