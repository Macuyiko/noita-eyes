# Distinct nonce messages can outlive their reference path

The stronger universal claim is false: a shared body prefix that avoids
the two DISTINCT nonce labels need not remain readable on the no-nonce
reference deck indefinitely. This does NOT refute the proposed cipher or
N901's protected-prefix lemma, and does not invalidate N902's five forced
reference steps. It prevents a general shortcut to unguarded long paths.

Concrete counterexample, emit/swap(h,h+D)/RIGHT S:

* n=7, D=1, S=2, K=3; identity initial deck [0,1,2,3,4,5,6].
* Distinct nonce heads/outputs0and2; passive partners1and3.
* Shared body: [5,4,3,5,4,6,5,1,6,3,1,3,4]. Neither nonce appears.
* First body's heads: [0,1,2,0,1,1,0,0,1,2,0,0,1].
* Second body's heads: [0,1,1,0,1,2,0,2,2,2,2,0,2].
* Reference reads the first12cells at [0,1,2,0,1,1,0,2,1,2,2,0].
  The thirteenth card4 lies at head4, outside [0,3), while both actual
  panels read it legally at heads1and2. Failure body index12/raw index13.

The parameters also satisfy universal no-doubles K<=D+S<=n-K. No adjacent
body doubles occur. Partner3 first appears at body2, partner1 at body7;
after that both panels are unprotected. Before that, N901's implication
holds. Different inputs and later equal current inputs are both legal;
no whole-plaintext or full-state equality was imposed or inferred.

Small breadth-first search stopped at this first counterexample after
10674expanded edges/144configurations/~0.032s. Some earlier configurations
hit state/depth caps;136were exhausted. This is a found witness, not a
claim of globally shortest failure. Identity roots normalize card names;
arbitrary root labels are not independent trials. All offsets satisfy
the frozen universal no-doubles predicate. Search scope/caps in PLAN.md.

Separately, exact83D33S8K41 beam64/depth40 found no counterexample in
300015edges/~2.73s, reaching4lexicographic nonce-head pairs (3to depth cap).
It discarded198892candidate states. The300000edge budget overran by15
because the stop was checked between branch batches. This overrun is
reported, not hidden or used as significance. No retries or changed
priorities. This bounded negative proves NOTHING about indefinite
reference legality in the exact83-card slice, and the7-card counterexample
does not establish such an83-card counterexample by itself.

Independent checker never imports the producer. It replays both complete
nonce+body input words using stationary card positions, verifies every
emitted symbol/head bound, nonce exclusion, distinct partners, earliest
reference failure and every protected-prefix condition. Known unguarded
single-panel negative and unchanged source899000 five-cell reference
[23,14,1,1,9] pass. Exact states/inputs/key/code/source/corpus hashes are
in result.json/audit.json. Full sole data/corpus.json1036 loaded; no actual
key fit, SAT run, recovered key, language or solution. All target data was
already exposed. Raw coordinates zero-based/header-inclusive/half-open;
explicit body indices exclude the first symbol.

Do not add unconditional reference constraints for all long common runs
based on a general theorem. Longer paths require a proof for the EXACT
83-card parameters, a protected-panel guard, or an explicitly conditional
plaintext premise. With N902recovery stillUNKNOWN, this result supplies
no reason for another unchangedlarge solver run. Puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_reference_limit/run.py, then check.py and register.py.
