# Full-pair conditional search still fails recovery

No coherent Eyes plaintext or recovered key. Actual and control full outputs
(18strings/4108expanded characters) are incoherent. Both fresh diagnostics also
recover poorly:191/696and213/696reserve characters. This supplies no calibrated
exclusion of the learned-digraph model.

The unchanged hypothesis assigns83distinct two-character strings from EN37's
1369pairs, concatenated without overlap, with raw0external. English37quadgrams
plus monogram KL remain a language-prior heuristic, not a normalized restricted-
codebook/no-repeat likelihood. No source strings, cribs or plaintext alignments
are fitted. Whole actual/control reserve scores are-4.305506and-4.461995per
character; a score advantage with incoherent text is not meaning or a p-value.

The new operation evaluated every possible replacement for BOTH characters of
one symbol, rather than changing a single endpoint or swapping existing pairs.
Exactly1287choices remain legal after excluding82pairs owned by other labels.
An annealed heat bath sampled those conditional scores. Eight starts of16random-
order sweeps (83updates each) ran per fit, with15to0.5temperature. All four fits
finished:32starts,42496block updates,54692352valid pair scores,512sweep checkpoints.
No timeout, correction, resource extension or parameter change occurred.

This is not an equal-work comparison to N346, and the diagnostics use fresh keys
347001/347002, not its two instances. Shared language-model generated text is
not natural-prose or resource-independent validation. No coverage filtering or
source replacement occurred. All profiles were prospectively exploratory
regardless of diagnostic success. Both true keys still outscore selected keys
on training in a disclosed post-selection/no-refit diagnosis: true-1992.339versus
selected-3120.075, and true-2108.221versus selected-3194.091. The run failed to
find known better solutions; it does not identify the unique cause.

All eight best maps per fit were retained, alongside final and each sweep's
map/score. Selection used the highest prefix score only. Key-only files were
frozen before reserve/fulltext expansion. Neither word-like fragments nor
truth were used to refit. Initial pair weights, full pair vocabulary, framing,
language objective and data split were unchanged from N346.

Full sole corpus1036cells retained/body1027pairs2054characters/prefix679pairs
1358characters/reserve348pairs696characters. Raw coordinates zero-based,
header-inclusive, half-open; rawposition r>=1maps to expandedboundary2*(r-1).
No panel/split scoring joins. All data/source/model exposed; retrospective,
not blind validation. The same N242control receives identical search/selection
budget, preserves counts/bigrams/repeated-fourgram multiplicities and differs
in prefix rawtrigram Counter. One control is not a statistical null.

Before fits, two complete1369candidate vectors were compared with full scalar
rescoring, including a zero-observation label and all uniqueness exclusions.
Independent check.py validates2574finite changes/164invalid choices, regenerates
both true pools/streams/metadata, checks64retained best/final maps plus512sweep
maps/scores, all selection/freezes/fulltexts/recovery counts/coordinates/hashes.
Model table identity is bound to N346's independent full Counter-based table
audit; the builder is shared, not independently rederived again here. PASS.
All conditional draws/full-size vectors/global optimum are not certified.
No historical files were edited by reused current helpers; their fit/main
functions were never called.

Result SHA-256:
fa04e2a84f737dc592fd8c4a3b68cbc3000a431f6e142c952df737bddc4a0865

Checker SHA-256:
70b86c4e1af833ce21c092eb1949c4a1a1edff4680d51bf02f1075870a3c6c76

Exact corpus/code/plan/model/input/key and source dependency hashes in
result.json, check.json and per-fit freezes. Recheck:

    uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -X utf8 -B experiments/digraph_heatbath/check.py

This recovery method is parked. No automatic sweeps/temperature/mixture/runtime
or other optimizer variants follow this failure. General codeword mechanisms
remain unresolved. The puzzle is unsolved.
