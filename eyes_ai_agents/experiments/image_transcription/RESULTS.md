# N10 — local image retranscription

**Observed: exact local agreement. Not a puzzle solution or game-build audit.**

The frozen pixel-only procedure in PROTOCOL.md classified all **3,108 glyphs**
in both retained WebPs. It found 11×7 boxes, horizontal pitch 12, vertical pitch
7 and left origin 15. Five exact binary templates have residual pupil centroids
at center/up/right/down/left; the enlarged template gallery was visually checked.
No numeric reference labels trained or relabeled the classifier.

Every glyph, row length and panel boundary matches data/raw/messages.txt.
The documented triangle reading then matches **all 1,036 values** in the full
data/corpus.json. The report retains every glyph box and symbol-to-glyph triple.
Corpus coordinates are zero-based, header-inclusive, half-open; image boxes and
raw-row coordinates are separately named, zero-based, half-open.

An independent full-image bit-row scanner (no connected-component extraction
or eyes.py imports) confirms all boxes, labels, rows and triangle values. Both
implementations recover 16 seeded synthetic images and two global pupil
rotations, and report UNKNOWN for two unrecognized pupil-pattern controls.
These are recovery/recognition controls, not independent historical samples.

## Reproduce

```text
uv run --no-project --with pillow python -B experiments/image_transcription/run.py
uv run --no-project --with pillow python -B experiments/image_transcription/check.py
```

- Full report: results/image_transcription.json, SHA-256
  `ccebe90bb7069ea7a81707e684050d39d57bc5f89441bf07933d43a9fd0634eb`.
- Independent audit: results/image_transcription_audit.json, SHA-256
  `1745500fa6f49c315f329ba5fca1641b887262260c4ae7bcd1abb170c6d68e5f`.
- Frozen geometry/templates: results/image_transcription_calibration.json.
- Visual evidence: results/image_transcription_templates.png.
- Exact input/code/protocol hashes are in the report; the sole analysis corpus
  remains data/corpus.json, SHA-256
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

All images and numeric targets were previously exposed in this project; this
is not a blind historical discovery. These are annotated legacy diagrams, not
authenticated original game extracts. Agreement does not establish independent
upstream sources, author-intended grouping, mechanism, key, plaintext or language.
N11 separately investigates public visual/storage antecedents.
