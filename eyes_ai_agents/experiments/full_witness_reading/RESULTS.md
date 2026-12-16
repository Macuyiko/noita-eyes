# The retained complete witness has no demonstrated character reading

This pass inspects one concrete existing key, evidence/full_fit.json, rather
than inventing another cipher family or rebuilding its permutations. All1036
canonical ciphertext cells physically decode to unique operation IDs and replay
exactly. Stored schedules, a separate card-position decoder and direct deck-list
decoding agree. The field named plaintexts in that legacy JSON contains operation
selectors, not established natural-language text. Authorship remains unverified.

## Exact structural observation

The key forces these operation streams at the beginning of two panels:

- W1[0:12] = [1,7,4,6] repeated three times.
- E3[0:12] = [4,6,1,7] repeated three times.

A fixed character assignment preserves those period4 repetitions. If injective,
the primitive period remains4; merging readings can shorten it but cannot remove
the period. This is not a language impossibility proof: intentional refrains,
other symbol units or additional stages remain possible. It supplies a concrete
reason not to treat a full operation replay as already recovered prose.

The exploratory descriptor was chosen after viewing the selector prefixes:
longest exact primitive-period1..8 spans with at least three full periods,
earliest-start tie break. No other keys, periods or framings were searched.
Only W1/E3 contain qualifying spans under this fixed descriptor. Positive and
one-cell-damaged mechanics examples behave as specified. Sixteen operation-ID
reorderings preserve all cipher outputs and transport the same periodic spans.
They are representation invariances, not statistical controls or independent
evidence. The independent checker uses reverse LCP versus forward scanning and
inverse card positions versus deck lists; all1036 cells and16576 reordered-key
cells agree. No semantic labels are inferred from row numbers.

## Separate character-assignment follow-up

After this observation, translation/PLAN.md separately freezes a lookup search
before any language fits. The physical key remains unchanged. Map its26 distinct
operation IDs injectively to lowercase English37 or Finnish40 characters, including
digits and space. This tests a fixed single-character readout, not every meaning
the operations might have. No general Noita alphabet bound is inferred.

Each fit has eight starts x250000 proposals, exact incremental four-gram+KL
scoring, and688-prefix selection followed by a frozen lookup on all1036 cells.
The original physical key was fitted to ALL target cells including the reserve;
this is not an independent historical held-out key prediction. Higher scores
alone are not plaintext evidence. The direct operation decode is already fixed.

Before actual fits, four fresh dictionary keys test lookup recovery on earlier
exposed N291 plaintexts. The earlier English0 passage contains27 distinct
characters and cannot fit an injective26-entry dictionary; this was observed
BEFORE the translation plan and is not silently truncated/merged. Both English
fixtures instead use the entire earlier English1 passage (25 characters) with
two different fresh keys. Finnish fixtures use the two entire earlier passages
(21 characters each). Thus English cases are not independent plaintext samples.
These are same-book, previously inspected passages; only dictionary keys are
fresh. Unobserved dictionary entries are not claimed recovered.

| Calibration | Correct reserved characters /348 |
|---|---:|
| English dictionary A |348|
| English dictionary B |348|
| Finnish dictionary A |346|
| Finnish dictionary B |348|

Both language gates pass90percent, so one actual mapping fit per profile runs.
All eighteen complete target strings were read. **Neither profile produces
coherent readings across the nine panels.** Small accidental fragments are not
promoted to plaintext. Actual best training objectives are about-3258 English
and-3024 Finnish; no statistical comparison or absence-of-all-translations proof
follows from them. This is a heuristic screen, not exhaustive optimization.

The result does not invalidate the witness's exact replay, exclude ordinary
GAK, prove the cipher's language, or reject contextual/homophonic/word-unit/
variable-length/additional-stage readings. No alphabet, source text or physical
key was retuned after the outcomes. No further lookup-profile sweep follows.
The retained key remains a compatibility witness with no established meaning.

## Audit and limits

Before fitting,128 native proposal mechanics checks per language cover both
swap and replacement, injection and rollback, comparing incremental deltas with
full scores. The initial launcher failed to import the existing language helper;
run.import_initial.py preserves that bootstrap failure. Only the module search
path was fixed before any mechanics or recovery/actual fits. No model parameter
or data changed. All six fits complete:48 starts/12million proposals.

An independent scalar source-Counter audit verifies every saved restart key and
score, selection, all full outputs and calibration accuracies, used language
terms directly from source counts (5527 English/6934 Finnish four-grams), input/
key/code/plan/parent/prior/source hashes, and all sixteen operation-ID transports
of each actual mapping. Shared dense model building is disclosed; scalar scoring
and source-term counting are separate from the native fitter. Not every native
proposal/global optimum is audited. No significance/null-distribution claim.

The sole full1036-cell corpus remains unchanged, with raw zero-based/header-
inclusive/half-open coordinates; the first cells are included. Synthetic lookup
fixtures are explicit and never substitute for it. Older code is not an executable
dependency; only small current helpers are reused and hash-bound. The full puzzle
remains unsolved with no recovered historical key or established plaintext.

Operation-stream result SHA-256:
`ca23405790002dfa858657b70c2edad80058311a690e9627b0e59cb1005b01c7`.
Translation result SHA-256:
`26f6f7003f402aaeeb1ba04dd698856e82f2d48e05753de2f88a63962ae237bc`.
Audits: `uv run --no-project python -B experiments/full_witness_reading/check.py`
and `uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -B experiments/full_witness_reading/translation/check.py`.
