# Both frequency-estimated roots resist single-swap physical repair

Neither frozen N913 candidate has a strictly improving single transposition
under the physical illegal-body-read objective. All 3403 neighbors of each
candidate were evaluated, then independently replayed with a literal rotating
array. Uniform case stays135illegal reads/two true root positions; biased case
stays37illegal reads/33true root positions. Both stop LOCAL_MINIMUM after one
scan (~0.0345/~0.0329 seconds). The 180-second and200move caps were not reached.
No key or plaintext was recovered; actual Eyes fitting remains UNRUN.

This is a new *repair diagnostic* of previously exposed estimated roots, not
a retest or reinterpretation of N913 success. Physical-only steepest descent
was previously tested in N806/807 from deliberately damaged true keys and
random keys; N809's coordinated moves also failed general recovery. Here the
initial roots come exactly from a completed frequency search, not oracle
damage or manually selected true positions. Both inputs are all1036cells,
83D33RIGHTS8K41, common root, arbitrary first83head/no plaintext ties/language.
The objective is only number of illegal body heads, not weighted fitness.
Lexicographic swap ties, strict improvements only, no sideways moves/restarts.
Both cases always run. No three-cycle/SAT rescue was added after evaluation.

A local minimum is not a global minimum, a basin-size estimate or an exclusion
of Naugam. There may be improving larger coordinated changes or non-monotone
paths. Correct individual positions in the biased candidate do not imply a
successful full key or a demonstrated generic recovery basin. The two cases
are coupled and exposed; no significance, holdout or performance generalization.

Preflight:1000seeded full83 literal/native score checks,120tiny all-root checks,
both planted roots replay0bad/allinputs. Final audit independently checks all
6806 full-length neighbor scores, complete scans/tie choices, initial hashes,
terminal keys/error counts/inputs/stop reasons. Search uses pinned N913 native
profile with zero legal costs, making its score4096*bad. No production code
was changed in N913. Exact source/key/input/native/code/result hashes are in
preflight.json/result.json/audit.json. Sole actual data/corpus.json full1036
loaded/hashchecked only, allpreexposed, raw0based/header-inclusive/half-open.
Baseline verification is consistency evidence, not a decryption claim.

Next useful solver question is whether a complete joint constraint model can
repair *estimated* bindings without treating any estimated binding as truth.
Core-guided removal of root assumptions is different from three-cycle score
descent, but would need a separate frozen correctness/recovery test. Do not
rerun an unchanged failed descent or call correct planted positions plaintext.
