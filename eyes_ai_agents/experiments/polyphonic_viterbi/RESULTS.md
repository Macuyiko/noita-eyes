# Non-oracle paired-reading search fails recovery

N298 made order reconstruction cheap with supplied oriented readings AND known
plaintext prefixes. This experiment removes both oracle inputs from the fitter.
It learns two character candidates per raw symbol, with a latent branch at each
occurrence. This relaxes omission: repeated ciphertext edges need not share a
branch, and neither a common deck order nor neighboring-reading constraints are
enforced. Passing would still need an exact omission key reconstruction.

For each frozen pair key, an eight-state Viterbi decoder exactly maximizes the
conditional four-gram sum. The selected path then receives the original N06
monogram KL prior. It does NOT jointly optimize that global prior during DP.
First three characters have no four-gram terms. Tie handling is fixed in PLAN.md.
Full-row decoding after key freeze uses future ciphertext context; this is not
a causal next-symbol forecast. Reserve plaintext never selects a key.

Fresh unknown83-order/rank/carrier keys generate four full-nine-panel plants.
English37/Finnish40 models include letters, digits and space; neither alphabet
is established for Noita. Texts are fixed offsets9000/12000 in each known source
book's final10percent, outside the first70percent used to train its model.
These are same-book calibration passages, not cross-author generalization or
secret historical text. No output rejection, coverage conditioning or resampling.
The fitter receives ciphertext prefixes and language tables only. Supervisory
code knows the synthetic truth; no process/human blinding is claimed.

| Case | Learned pairs: reserve correct /348 | Supplied true pairs /348 |
|---|---:|---:|
| English0 |29 (8.33%)|335 (96.26%)|
| English1 |28 (8.05%)|339 (97.41%)|
| Finnish0 |27 (7.76%)|330 (94.83%)|
| Finnish1 |19 (5.46%)|326 (93.68%)|

Each learned-key fit completes eight starts x25000 proposals:32 starts and
800000 proposals total. The highest688-prefix objective freezes a key before
348-reserve evaluation. Neither language meets the frozen90percent gate on
both plants, so **all actual Eyes and matched-control fits remain UNRUN**.
No larger alphabet, extra seeds, budget extension or altered objective follows.
All four supplied-pair diagnostics run separately and never initialize/select
unknown keys. Their accuracy is not recovered-readings performance.

After selection, scoring the true pair key on the training objective gives
better values in every case (roughly149–235 objective units). Thus the search
misses known better keys. This does not establish global optimality, uniqueness,
identifiability or that the relaxed objective always prefers historical truth.
The result is a failed learner, not exclusion of omission, two-readings ciphers,
English/Finnish, larger alphabets, or any actual plaintext hypothesis.

Preflight twelve toy fixtures exhaust1008 branch paths, checking Viterbi maxima,
tie replay and reconstructed composite scores. Singleton-pair static/sensitivity
controls also pass; they are not statistical nulls. All four physical encoders
roundtrip before fitting. An independent backward DP checks optimum four-gram
values for every saved restart key and full selected/diagnostic decode. Separate
Counter scoring verifies every used language term directly from source counts
(5405 English/4952 Finnish distinct four-grams), source normalization, unigrams,
all32 restart scores, selection, all full outputs and reserve counts, oracle
construction, physical deletion, budgets and current hashes. All pass. The
forward tie-policy replay helper and dense model builder are SHARED; backward
optimality and Counter/source scoring are separate implementations. No audit
of every annealing proposal or proof of optimal pair keys is claimed.

All nine1036-cell shapes are retained; training688/reserve348, first cells
ordinary in this hypothesis. Raw positions are zero-based/header-inclusive/
half-open. The sole analysis corpus is loaded and hashchecked unchanged;
synthetic calibration inputs are explicitly separate, never substituted for it.
All target data are previously exposed. No target significance or blind discovery.

Result SHA-256: `d95235af830cf085cd7e86dd08bf2ffb035a87cd91ebb8b2acbb863f5ab5ac11`.
Checker SHA-256: `9284a04674f47babad3d0acc0d317dd1665d2562e949b0bad7101ba5b806573e`.
Exact sources/models/inputs/keys/dependency hashes and selected texts are retained
in result.json; independent audit summary and true-key diagnostic scores are in
check.json. Reproduce the audit with:
`uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -B experiments/polyphonic_viterbi/check.py`.

No actual key, mechanism, plaintext, language or solution is established.
