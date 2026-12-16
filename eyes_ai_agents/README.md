# Noita Eyes: minimal evidence baseline

**Unsolved. No recovered mechanism, key, plaintext, or language is claimed.**

This is a deliberately small restart, not a continuation of the previous
codebook campaign. It preserves the transcription, a reproducible trigram
reading, direct structural observations, and two *fitted-model counterexamples*.
Historical conclusions are indexed, not inherited as facts.

## Start here

1. Read [facts](docs/FACTS.md) and [corrections](docs/CORRECTIONS.md).
2. Run (Python 3.10+, standard library only):

   ```text
   python -B verify.py
   python -B audit.py
   ```

   On this Windows machine, `python` is not on PATH. Use the installed `uv`:

   ```text
   uv run --no-project python -B verify.py
   uv run --no-project python -B audit.py
   ```

   `audit.py` prints a short summary; `audit.py --json` prints the detailed report.

3. Consult [ledger.csv](ledger.csv) before proposing an experiment.
4. Use [the short protocol](docs/PROTOCOL.md). No cipher family has priority.

`verify.py` checks SHA-256 integrity, reparses raw glyph rows, compares a separate
stored trigram transcription, checks all corpus lengths and the frozen baseline,
replays both fitted witnesses, checks the prefix witness's first unseen failures,
and runs the small unit suite. It writes nothing and needs no old workspace.
Passing it verifies **this baseline**, not a decryption or historical authorship.
`SHA256SUMS.txt` pins the baseline and reviewed documentation/ledger updates:
intentional edits require a reviewed manifest update. Experiment reports carry
their own input/code hashes. Hash agreement alone does not validate conclusions.

## Contents

- `data/raw/messages.txt`: byte-preserved legacy transcription, including its
  historical commentary; only the nine numbered glyph blocks are parsed.
- `data/raw/east.webp`, `west.webp`: small legacy glyph images for visual review.
- `data/reference_trigrams.json`: byte-preserved numeric reference.
- `data/corpus.json`: generated, full nine-panel analysis corpus (no equalities).
- `data/relations.json`: legacy window coordinates, with partial maps recomputed
  from ciphertext on every audit; no plaintext equality is implied.
- `eyes.py`: strict parser, position mapping, equality patterns, partial maps.
- `audit.py`: deterministic baseline, literal common runs, fitted-key replay.
- `evidence/`: two legacy witnesses, retained to demonstrate the limitations of fit.
- `results/baseline.json`: reproducible measurements, not a solution score.
- `provenance.json`: source paths/hashes and explicit provenance limitations.
- `archive_index.csv`: hash-pinned pointers into the old workspace; optional.

The retained input files agree. [Pixel retranscription](experiments/image_transcription/RESULTS.md)
independently checks all 3,108 glyphs and 1,036 derived symbols.
[Public-source validation](experiments/input_provenance/RESULTS.md) finds shared
Wiki image content and exact agreement with Xkeeper0's published storage table.
Upstream independence and original game-build authenticity have **not** been
established. The trigram reading is a convention, not proof of the author's encoding.

## Deliberately not imported

No plaintext cribs as truth, inferred codebook, masked training corpus, solver
stack, bulk language models, old status summaries, or multi-megabyte research
log. The old workspace is not deleted or changed. Its absence does not prevent
baseline verification. The included images are not authenticated game-build
extracts. Pixel-level retranscription is complete; original-build authentication
and authenticated construction clues remain unresolved.

No genuinely unseen target is supplied here. Splits of this already-inspected
corpus are retrospective cross-validation, not an untouched historical holdout.

## Solver diagnostics

Use 16 workers by default for substantial CP-SAT searches on this workstation;
tiny correctness fixtures can use one. Save `log_search_progress` output to an
experiment log, including the start of search, and retain final branches and
conflicts. Report whether search began and how much time presolve consumed;
an UNKNOWN status alone does not distinguish presolve from an unsuccessful
search. Keep frozen historical runs unchanged when improving instrumentation.
