# N58 — three token recoveries, but the complete gate failed

**No Noita fitting occurred.** Three of four fixed variable-length-token
recoveries pass; the fourth fails badly. The frozen requirement was ALLfour,
so this pipeline remains UNKNOWN_METHODand the target/control fits were not run.
This is neither a cipher/language exclusion nor a plaintext lead.

## Model and reason for testing it

N06tested single-character raw homophony; N52's constant-only theorem assumes
stationary overlapping stride-one blocks. Neither establishes a result for this
NONoverlapping variable-length dictionary. N58tests one different granularity,
not a modified N57deck optimizer.

One unknown permutation maps83raw symbols to83distinct strings:26English letters,
26doubled letters and31other bigrams fixed by pinned Holmes training counts:

```text
th he in er an ha re ou es nd at ed to en st on is hi ea it nt as et ti ng ve me ar of or se
```

At each raw step, compute each token's product of character-LMprobabilities,
normalize over this inventory EXCLUDINGthe previously emitted token, and emit
its raw label. All first symbols are ordinary. The LMstarts with p1/P2/P3then
P4, using last3decoded characters; no deck, clock, fitted strings, spaces,
homophones, plaintext alignments or header exceptions. The no-repeat denominator
is recomputed under the current context/key, not a constant or omitted term.
`DERIVATION.md` gives exact normalization, locality and coordinate conversion.

The inventory is a hypothesis, not a construction clue. Because the canonical
corpus uses all83labels, this particular bijection would force every inventory
token to appear, including qq,jjandxx. This restrictive consequence was recorded
BEFOREfit outcomes, not used to retune the dictionary. It is not a general
variable-length cipher or English exclusion.

## Frozen full-size calibration outcomes

Each independent worker receives ONLY688ciphertext prefix tokens and the fixed
language/inventory model. Eight random-key restarts x250000pair-swap proposals
per dataset; training-only strict-best selection, then348suffix tokens evaluated.
All32restarts/8000000proposals complete normally without timeout.

| Positive | Construction | Training exact token IDs /688 | Frozen suffix exact token IDs /348 | Gate |
|---|---|---:|---:|---|
|0|Specified token-LMsample|688|348|PASS|
|1|Specified token-LMsample|688|347|PASS|
|2|Frankenstein start31401, DPtokenization|682|345|PASS|
|3|Frankenstein start207968, DPtokenization|148|77|FAIL|

Passing requires>=90percent on BOTHsplits for EVERYpositive. Positive3is21.5percent
training/22.1percent suffix, so the complete gate fails. Positive1's one wrong
suffix token and positive2's six training/three suffix errors remain wrong,
not repaired or changed to UNKNOWN. No alternate restart/source/seed/string
inventory or extra budget was selected after seeing them.

The two prose sources use a no-adjacent-equal-token dynamic program with
length2preferred when the remaining lookahead is segmentable. Two-character
lookahead per desired raw token guarantees sufficient tokens, and source
advances by the ACTUALdecoded character lengths without gaps. This tokenizer
is not the exact token-LMsampling distribution; its cross-author recoveries
must be recorded separately from the two model-generated positives.

Observed raw-label coverage in training/full corpus is65/65,64/65,69/70,63/67
for positives0..3. Unobserved map entries are not independently recovered merely
because a complete permutation was selected. The real corpus has83observed
labels, including all rare-token obligations; synthetic capability is not a
proof that full target support is equally easy. No coverage retries occurred.

There are832792accepted swaps across all32restarts (includes indistinguishable
unobserved-label exchanges). Timed worker search/checkpoint loops total64.556700seconds,
excluding model loading/JITcompilation. All four exit0and are reaped. The900second
per-fit parent deadlines are not reached; no partial candidate is admitted.
Current/best traces every25000proposals are dependent trajectory points, not
independent replications or proof of global optimization.

## Preflight and independent checks

- All18279length0..3character histories x84previous-token/start choices:
  **1535436normalizers** checked against separately reconstructed probabilities.
-128direct character-product fixtures,128deduplicated cache/literal swap trials
  including acceptance/rejection, unequal token lengths and panel boundaries.
-64small cases x24complete keys =1536exhaustive key scores agree with literal
  character-history scoring;64transported global raw/key conjugations invariant.
- Six negatives reject a bad normalizer, fixed previous-token denominator,
  token/character coordinate confusion, malformed key, adjacent raw doubles and
  suffix contamination. No preflight failure or protocol repair occurred.

The16N44controls were independently reconstructed BEFOREfits. They preserve
named panel/prefix/suffix histograms, all within-panel repetition patterns,
no doubles and all534N15pinned context cells. Each differs and is not a single
global raw renaming. This is admission/preparation ONLY: **ZEROcontrol fits**,
because calibration fails. Their prepared existence is not a significance test.

The calibration snapshot was independently audited inside the producer BEFORE
its target-admission decision. That audit passes the saved outcomes, including
the failed gate; it does not turn the gate green. The final independent audit
again reconstructs the inventory, LMwith literal Counters, both source/token
generators, DPvia a separate bottom-up algorithm, all128cache fixtures and1536
tiny scores,64conjugations and16controls. It replays every retained best/current
key (64states), recomputes every selected plaintext and score, checks training-
only selection, seeds/proposal/trace counters, original worker inputs/outputs,
process exit/reap and evaluation/coordinate conversions.

The checker imports no N58producer; its character-model/normalization functions
reuse the explicitly namespaced prior independent N57checker, hash-bound here.
Checks are separate same-agent implementations, not independent human review.
Neither audit replays every discarded full-size swap or establishes global
optimality. The final producer remains byte-preserved with audit-pending status;
the separate completed artifacts supply the scoped audit evidence.

## Exact bindings and reproduction

- Sole full analysis corpus SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Holmes bytes: `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Frankenstein bytes: `2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
- Character p1/P2/P3/P4model:
  `f0a8b3790f4d8838d6dd82b7ae54a18446233eec3b9c886ea74d6a1e0c13d1ec`.
- Token inventory/probability model:
  `b83b4f7fea7e2ba7afebb02a5e44e79116113506a278d7ab44e2f9402ac5c82c`.
- Preflight: `da41b484108fce0b745ccd2b1c78a9cbfc90b2409a771b8f4b21cfc240cbfdb5`.
- Original calibration snapshot:
  `32c03076da741dffd196d82e016196586f1862bf217fbdccd3ff78e359eb0cb9`.
- Original final result:
  `66c6504f25984e7687b666e6d5adaab1ed4fb76645b530880ddb031768f8434f`.
- Calibration audit: `38a22c28585212db53f9ddb3023d9f61fd4c3d0c4917eb275833fa423c819538`.
- Final audit: `ff986257389ffde493fe694e8bf6042ad3e99d0837a69bdf92bd836531c63461`.

Reports bind exact protocol/code/resource/input/key/worker hashes. Synthetic
keys are domain-separated; language resources and possible passage text have
been exposed previously. The full1036cell canonical corpus is loaded for
integrity and preparation of the predeclared controls; no target likelihood,
map/letter fit, source alignment, header change or target decoding occurs.
Plaintexts in the report are calibration outputs, not Noita text.

Ciphertext coordinates are zero-based/header-inclusive/half-open TOKENintervals.
Each decoded panel stores explicit cumulative plaintext CHARACTERboundaries.
Candidate token accuracy is not character accuracy when token lengths differ;
no silent realignment or truncated corpus is used.

The permutation key costs log2(83!)about413.899bits BEFORE inventory/language/
model/resource/selection costs. Correct probability normalization and short key
encoding do not authenticate a historical cipher or establish plaintext meaning.

```text
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 --with scipy==1.18.1 python -B experiments/token_dictionary/test_engine.py
uv run --no-project --with numpy==2.5.4 --with numba==0.68.1 --with scipy==1.18.1 python -B experiments/token_dictionary/run.py
uv run --no-project --with numpy==2.5.4 python -B experiments/token_dictionary/check.py
uv run --no-project python -B verify.py
```

Original artifact writers refuse overwrites; worker checkpoints update only
their own newly created experiment files.

After the reviewed N58ledger entry and ledger-only manifest update,
`verify.py` passes14tests,24hash-pinned files and72scoped ledger entries.
This checks baseline consistency, not the complete solving objective.

## Actual full-goal audit

| Required deliverable | Evidence/state |
|---|---|
|Complete historical mechanism/key for every canonical symbol|NOTrecovered; N58target admission failed.|
|Meaningful full plaintext/language for all nine panels|NOTestablished; calibration source/probabilities are hypotheses only.|
|Independent distinguishing solution validation|NOTachieved; scoped implementation audits and three synthetic recoveries are not a solution.|

No prior failure, UNKNOWNor exclusion is rewritten. Full goal stays active;
the fourth failure and the restrictive inventory/support mismatch must be
preserved, not bypassed to enable target fitting.
