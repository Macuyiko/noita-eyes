# Independent local glyph-image retranscription

## Question and provenance boundary

Independently extract every eye glyph from retained data/raw/east.webp and
west.webp and compare it with the stored raw rows and full data/corpus.json.
The images are annotated legacy diagrams, NOT authenticated game-build
extracts. Agreement establishes local image/transcription consistency only,
not independent upstream provenance, authorship, language or decryption.

Ledger H04 is an unrerun historical pixel report. Do not import its algorithm,
coordinates, templates, outputs or old research framework. Do not use numeric
transcription/corpus labels to train image classification. No cipher family or
plaintext alignment is part of this test. The sole cryptanalytic corpus stays
data/corpus.json; extracted image rows are validation evidence, not a silent
replacement corpus. All original inputs remain unchanged.

## Frozen pixel/geometric model

Decode images with Pillow to grayscale, threshold at value <128. Use eight-
connected dark-pixel components. The glyph outline is a repeated small wide
component; choose the modal (width,height) among component boxes satisfying
width>=7, height>=3, width>=1.5*height, width<=16, height<=9. Require the same
modal glyph box on both images. This geometry comes from pixels, not expected
digit counts. Extract the FULL rectangular binary patch, including detached
interior pupil pixels; ignore small detached components as separate objects.

Require exactly five distinct binary glyph patches across both images. Infer
the common outline by pixelwise intersection of these five patches. For each
patch, subtract the common outline and measure its remaining dark-pixel
centroid relative to the geometric patch center. The uniquely smallest radius
is center=0. Other classes use the uniquely dominant centroid axis/sign:
up=1, right=2, down=3, left=4. Require exactly one class per direction, no empty
pupil residual, and no directional ties. Unclassified/extra patterns mean
UNKNOWN; never force a nearest template or relabel by a reference string.

Group glyphs by identical image y coordinate, order by x, infer horizontal
pitch from the modal consecutive x gap and vertical pitch from the modal row
gap. Require exact within-row pitch. Gaps greater than two vertical pitches
separate panels. Require alternating row offsets of half the horizontal pitch
within each panel and the same reset origin. Panel ordering is top-to-bottom,
E1..E5 and W1..W4 as captioned, but glyph counts and values are not used to
choose geometry. A failure is recorded, not repaired after corpus comparison.

Freeze this one threshold, modal geometry, five exact templates, geometric
direction map and grid before opening the numeric reference for comparison.
No hyperparameter, threshold sweep, fuzzy recognition, edit repair or exception
is allowed. Metadata/pixel inspection before execution is calibration, not a
blind historical discovery. Both images and all numeric target data have been
seen in this project already.

## Comparison and coordinates

Extract all rows and then parse only the nine numbered glyph blocks of the
stored text independently of eyes.py. Compare each raw glyph, row length and
panel boundary, without cropping either input to a common length. Independently
apply the documented alternating triangle reading and base-5 conversion to
the extracted rows and compare all nine full canonical arrays. No plaintext
equality or author-intended encoding is thereby established.

Corpus positions are zero-based, header-inclusive; intervals are half-open.
Raw-row coordinates (panel,row,column) and image pixel boxes (left,top,right,
bottom) are separately named, zero-based, half-open. Record the source image
pixel box of every glyph and coordinate triples for each derived symbol.

## Recovery, controls, budget and stop

- Build eight synthetic images per side by repainting the same detected glyph
  boxes with seeded random choices among the five frozen templates on a white
  background. Use the SAME extraction/grid/classification procedure; require
  exact recovery of all planted digit rows. Synthetic drawings are calibration,
  never substitutes for the canonical analysis corpus.
- Rotate pupil classes 1->2->3->4->1, leaving 0 fixed, in every original glyph
  box. Preserve every outline, location and row length; require exact detection
  of the known changed transcription and disagreement with the original rows.
- Introduce an unrecognized interior pupil pattern in one glyph box, preserving
  its outline/grid. With templates frozen, require UNKNOWN, not forced decoding.
- Independently audit the source crops and geometric direction labels; render
  enlarged five-template evidence for human visual review. No digit reference
  may be used to relabel a template after comparison.

One threshold, one modal box, five exact templates and one fixed geometry rule;
16 synthetic recovery images, two global pupil-rotation controls and two
unknown-pattern controls. Seed 2026102709. No statistical significance claim or
independent historical holdout. Any discrepancy/UNKNOWN is reported with exact
coordinates; do not rewrite it into success by retuning after evaluation.

Record input/code/protocol/template hashes, image metadata, all extracted rows,
comparisons, controls and limitations in results and ledger.csv. Keep the core
and raw inputs unchanged. Run python -B verify.py before baseline claims.
Upstream source investigation, if relevant clues exist, is separate from pixel
agreement and must distinguish supplied evidence from authenticated originals.
