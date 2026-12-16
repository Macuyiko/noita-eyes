# Safe opening cores for public full-domain nonce initialization

N897 establishes the weaker opening constraints needed for a distinct
initialization hypothesis: raw0 selects any card in a common root, applies
the same fixed-offset swap/rotation, then body heads use the fixed window.
No nine free decks, ordinary-first restrictions, crib/PT equality policy,
language, or header-role assertion. N869's bare D33/S8/K41 nativeUNKNOWN
remains valid; this is new identifying inference, not its retry or exclusion.

For m distinct nonces and a common body prefix excluding their nonce labels,
nested nonempty sets share the ENTIRE input word. Lose at most one panel
per NEW CT label INCLUDING THE FIRST, none on repeats. Bound=max(1,m-distinct).
Each nonnonce card was initially passively touched in at most one panel;
common subsequent permutations preserve the other positions. Full proof
in THEOREM.md. No universal no-double or unwrapped-offset condition required.
The ordinary-first bound m-distinct+1/all-first-body-heads-equal is invalid here.

Two explicit83-card D36/S1/bodyK37 constructions make that distinction
concrete. Eight versus one different first body heads fit all actual first
labels plus66 (18cells). Seven(36,36),one(36,0),one(0,36) fit first labels
plus[66,5] (27cells). Largest whole-word classes8 and7 attain the weaker
bounds. These are deliberately exposed raw[0:2)/[0:3) PREFIX FIXTURES,
not full1036 replays or historical keys. Remaining root labels filled once
in sorted order, no seed search/repair. Independent stationary replay,
all root/word/state hashes and source-prefix coordinates are recorded.

Complete finite validation:10609 parameter/nonce-group
configurations at n5/7/9, ALL D/S, specified complete first-head groups,
body continuations through fixed depth4. 284342
canonical prefixes/110707 repeated-label cases;
3148 first-body outlier cases. Reverse-labelled
roots have equal canonical traces. Independent stationary-location/maximal-
subset auditor checks all568684 physical prefixes,
domains/counts/trace hashes. Label-renaming equivariance and induction, not
83! enumeration, support the general theorem. Producer7.169303s,
auditor2.892251s, frozen90s guards; depth4 explicit, no hidden cap.

Three independently replayed premise-negative controls isolate allowing
nonce labels in the shared body prefix, different roots, or repeated nonce
labels. Each breaks the stated bound while keeping the other premises.
All use universal-no-body-double parameters. Header-to-body doubles remain
legal and occur in the first control; no wrong ordinary-header ban.

Full sole actual data/corpus.json1036cells loaded, no substituted benchmark.
Symbolic extraction gives2eligible whole-word blocks: global9 raw[1:3)
with bounds8/7; B6 raw[1:5) with bounds5/4/3/2. Which panels survive and
which input indices/letters occur remain unknown. All data exposed, no full
actual key fitting/native run/heldout prediction/pvalue/statisticalnull/
language/historical plaintext/solution. This is a construction and proof
needed before a separately frozen nonce recovery attempt, not recovery itself.

Initial script had two conditional-expression whitespace syntax errors;
it never executed experiment code. Syntax-only correction retained with
initial file/setup record; plan/model/budget/constructions unchanged.

Commands: uv.exe run --no-project python -B
experiments/naugam_nonce_prefix_core/run.py, check.py, then report.py.
Exact input/key/word/CT hashes in input_hashes.json; raw0-based,
header-inclusive, half-open coordinates.
