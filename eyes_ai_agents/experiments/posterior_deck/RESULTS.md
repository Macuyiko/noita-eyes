# N57 — coordinated posterior-deck recovery gate failed

**All four positives fail. No Noita fitting or plaintext recovery occurred.**
The entire-deck posterior proposal has the correct tested mathematical law and
shared-key Hastings correction, but none of its64184full-size attempts is
accepted. The finite search therefore supplies no recovery improvement over
its local moves. This is UNKNOWN_METHOD, not a cipher/language exclusion.

The actual mechanism/key, meaningful complete nine-panel plaintext and
independent distinguishing solution validation remain unachieved.

## New recovery question, not a repaired old result

N08/N14failed local/macro deck-map optimization. N56validated an exact ONEpanel
marginal and disproved the product shortcut for one common initial deck. N57
uses that reduction to sample a whole Qfrom an anchor's first-order posterior,
then corrects for the actual shared-Qorder3generative likelihood. Every trial
has ONEexplicit Qacross all panels; no product of independent deck marginals
is optimized. It also includes all normalized language start factors and exact
uniform-carrier pool factors, without the old decoded-frequency KLterm.

`PROTOCOL.md` froze four positives, four language-order controls and the complete
640000iteration budget before implementation/search. `DERIVATION.md` explains
FFBS, reverse unseen-list insertion and the UNTEMPEREDanchor proposal correction.
No temperature/anchor/seed/proposal/gate expansion followed these failures.

## Pre-fit law, flow and mechanics checks

| Check | Original result |
|---|---|
|32tiny n3/4/5posterior laws|1530physical initial decks,1202enumerated posterior paths; exact Fraction agreement including zero states|
|Correct shared-target MHflows, T1/T2|132304positive-deck-pair/temperature flows satisfy detailed balance (exact T1, floating square-root T2)|
|Incorrectly tempering the anchor correction|54620flow checks fail, retained as a negative fixture count|
|Independent literal-deck/scalar score cases|128cases, both first-order and order3generative likelihoods|
|Compiled full-size posterior samples|64complete permutations, compatible literal ranks and independent forward normalizers|
|Global transported raw-label/Qconjugations|64preserve physical ranks, decoded text and probabilities|
|Other negative fixtures|Malformed Q, missing Fletter, rank0allowed, false shared-product identity, omitted carriers and suffix contamination rejected|

The sampler's tiny law is enumerated symbolically and compared against a
separate physical-deck probability; compiled full-size samples are finite
mechanics checks, not enumeration of all83!outcomes. A valid transition kernel
does not imply rapid mixing, a recovered key or global optimization.

The first preflight command exited1because SciPy was absent from the Numba
matrix-multiplication environment. `PREFLIGHT_FAILURES.md` preserves the command
and diagnostic summary. Including pinned SciPy1.18.1resolved the dependency;
there was no full fit/evaluation before the successful preflight and no search
parameter change. The summary is not claimed to be a byte-complete stderr log.

## Original finite recovery outcomes

Every dataset completed4restarts x20000iterations. Fitters received ONLYthe
688ciphertext prefix cells and the Holmes language model. Full truth and348suffix
cells were evaluated in the parent only after highest-training-score selection.
The prefix-only workers' saved input/output/log hashes are independently checked.

| Dataset | Training correct /688 | Frozen suffix correct /348 | Posterior attempts / finite trials / accepted |
|---|---:|---:|---:|
|Positive0, order3LMsample|46|35|8058 /7264 /0|
|Positive1, order3LMsample|40|8|8003 /7335 /0|
|Positive2, Frankenstein offset92206|36|16|8028 /7379 /0|
|Positive3, Frankenstein offset251186|48|25|7945 /7280 /0|
|Control0, panel-letter shuffle|68|38|7975 /7241 /0|
|Control1, panel-letter shuffle|64|33|8105 /7343 /0|
|Control2, panel-letter shuffle|46|14|8109 /7326 /0|
|Control3, panel-letter shuffle|40|13|7961 /7225 /0|

Positive training recovery5.2–7.0percent and suffix recovery2.3–10.1percent are
far below BOTH>=90percent gates. All four fail, including the two positives
sampled directly from the frozen language prior, not just cross-author text.
Positive selected QKendall distances are1521–1886of3403pairs and selected Fmaps
match1–5of82nonzero rows. These are postselection diagnostics, not additional
selection criteria. No exact initial-key identity gate was imposed.

The four controls preserve panel plaintext letter counts and use the same
mechanical model/pool allocation but fresh independently seeded keys/carriers.
They destroy language order, not every named ciphertext histogram or cross-panel
copy. Their identical fit/selection budgets yield no useful positive recovery
advantage. This does not justify a Noita signal test or language exclusion.

No coverage retries were permitted: positive2has82distinct training raw labels,
all other positives/controls83. It was NOTreplaced, truncated, supplied the
missing label or barred from the frozen character-recovery gate.

## Search accounting and what acceptance zero means

| Move class | Attempted | Finite valid likelihood | Accepted |
|---|---:|---:|---:|
|Whole-Qposterior|64184|58393|0|
|Symmetric arbitrary Qtransposition|288288|287570|8986|
|Surjective Fmutation/swap|287528|263358|35674|
|Total|640000|609321|44660|

There are zero collapsed-anchor normalization failures: the64184posterior draws
return complete keys;5791are impossible under at least one OTHERpanel's first
output, and the remaining58393finite trials are rejected by the corrected
common-key likelihood rule. Accepted local counts can include unchanged/self
moves; they are not counts of independently useful recovered key changes.

The recorded zero posterior acceptance is not evidence that the correction is
optional or should be tempered away. It shows that this particular single-anchor
proposal/target/finite schedule does not move the global deck in the tested
runs. The saved counters alone do not isolate whether proposal concentration,
cross-panel mismatch or higher-order language differences dominate the rejection.
No new diagnostic refit, alternate temperature or truth-prefix rescue is used.

All workers finish normally (exit0, reaped); there are no timeouts or partial
candidate admissions. Total measured timed worker kernels13.085481seconds,
excluding model loading/JITcompilation; the600second per-dataset parent deadlines
are never reached. The report retains actual parent wait times separately.
Each1000iteration trace records current/best likelihood and accepted counters;
overlapping trajectory points are not independent replications.

## Independent audits and limits

`check.py` imports no producer. It reconstructs language probabilities from
literal ngram Counters, regenerates all eight full1036cell datasets with a
different physical position-table generator, replays all64retained best/current
restart keys with literal deck lists, recomputes normalized generative scores,
checks strict training-only selection, all accuracies, fixtures, hashes,
iteration/acceptance counters, trace endpoints and exact tiny posterior/flows.

`audit_boundary.py` separately checks all24saved worker files, prefix-only688cell
inputs, equality of original worker states with the parent report, process
exit/reap/deadline fields and selected-Q/Fdiagnostic comparisons. This is a saved
artifact/code boundary check, not OSsandbox attestation. Compile/startup has a
separate120second guard; the600second fit guard starts after READY.

Neither audit independently replays EVERYdiscarded full-size proposal or proves
global optimality/mixing. Both are separate same-agent code, not independent
human review. The full-size selected scores/decodes and exact tiny law/flow are
audited within those explicit limits. Original audit-pending producer JSON is
byte-preserved; the two separate completed audit artifacts supply verification.

## Bindings, model cost and reproduction

- Sole full corpus SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Holmes bytes: `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Frankenstein bytes: `2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
- Full p1/P2/P3/P4probability model:
  `f0a8b3790f4d8838d6dd82b7ae54a18446233eec3b9c886ea74d6a1e0c13d1ec`.
- Preflight: `9a8d0169e53d72c4c5695472a354efc427c6d7e3f82b697d20a4c181e4974614`.
- Original result: `abc27226bf9a93e9d173c1a56db0b4f6b7f56f9a8e61c6cdc0bb2869c779b011`.
- Independent state/model/source audit:
  `b4cf79a724c56064afabe434a02b02710ba0747d43de80d5e0ddb294b29839fa`.
- Independent process artifact audit:
  `bcdc04f422720a2bd1f4d09693e05c33671af2eef2093f17c3e6f477ee7984ed`.

The result/preflight bind exact protocol/code/resource/input/key hashes. Keys are
domain-separated from previous experiments; resources and possible passage text
were exposed previously. The target corpus is loaded FULL1036cells for lengths
and integrity ONLY: zero target likelihoods, key/map/source fits or new target
statistics. Coordinates are zero-based/header-inclusive/half-open. Training is
floor(2n/3)per panel (688), suffix348, never independently untouched historical data.

The unrestricted surjective-map prior has26!*S(82,26)choices,383.787846bits;
Qrequires log2(83!)=413.899301bits, total797.687146key bits before model/resources,
control/selection costs and unspecified plaintext meaning. Uniform carrier
choices remain additional generative entropy. This is not an evidenced concise
description of the historical puzzle.

```text
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 --with scipy==1.18.1 python -B experiments/posterior_deck/test_engine.py
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 --with scipy==1.18.1 python -B experiments/posterior_deck/run.py
uv run --no-project --with numpy==2.5.4 python -B experiments/posterior_deck/check.py
uv run --no-project python -B experiments/posterior_deck/audit_boundary.py
uv run --no-project python -B verify.py
```

Writers refuse overwriting original artifacts; the worker loop writes only its
own new checkpoint files. No gate/score/selection correction or rerun is needed
for the completed independent audits.

After the reviewed N57ledger entry and ledger-only manifest update,
`verify.py` passes14tests,24hash-pinned files and71scoped ledger entries.
This verifies baseline consistency, not the full cryptanalytic objective.

## Full-goal checklist — still unfinished

| Required deliverable | Evidence/state |
|---|---|
|Mechanism/key decoding all canonical cells|NOTrecovered; no target fit or target decoding.|
|Meaningful full nine-panel plaintext/language|NOTestablished; synthetic target truth is calibration only.|
|Independent distinguishing solution validation|NOTachieved; correct finite sampler/audits do not identify a historical construction.|

N08/N13/N14and N56remain unchanged. The full goal stays active. Further recovery
needs a substantively different source of coordination/information or independent
construction evidence, not relabeling this zero-acceptance failure as success.
