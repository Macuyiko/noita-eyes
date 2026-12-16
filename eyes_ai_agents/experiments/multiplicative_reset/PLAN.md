# N355: numeric multiplicative feedback with explicit zero reset

Model hypothesis: raw0 is a transmitted nonzero IV, not plaintext. For each
following nonzero raw c, r=c/previous mod83; r in2..82 is a homophonic input
code. One shared arbitrary map F(r) gives a character. Set previous=c. A raw0
in the body is a paragraph separator (retained as newline), carries no character,
and resets previous=1. Ratio1 is forbidden. No numeric relabeling/keyed state
ordering, logarithm, offset, password, alternate reset or timing is searched.
Any nonzero c=previous (or c=1 immediately after zero) is unencodable.

This is NOT N17's log(current-previous) restricted alphabet, nor adding an
alphabet to that failed test. Here the carrier is the multiplicative group of
the83-field, with explicit treatment of its absent zero. Unlike additive
autokey, the coordinate system is fixed and only F is learned. Zero's once-per-
panel pattern motivates one bounded model, not proof of a marker. No claim is
made about27, Finnish, the historical generator, or a general feedback family.

Sources: sole full data/corpus.json1036cells; cached EN/FI model texts only.
Use pinned N282model builder EN37/FI40 lowercase letters+digits+space, first70%
training smoothed conditional4grams plus monogram penalty. Reuse N06annealer
unchanged, eight starts x250000proposals per fit. Training scores select ONE
key; persist key before suffix evaluation. No suffix selection/refits. Character
mapping is homophonic, not limited to26characters and not required injective.

Coordinates raw0based/headerinclusive/halfopen; fit raw[1:floor(2*n/3)), reserve
raw[floor(2*n/3):n). Derived codes r-2 in0..80; entries81/82 of the reused83-entry
annealer have zero occurrences. Body zeros remain explicit separators, never
silently omitted corpus data. Split language segments at each paragraph; no
4gram crosses that boundary. Cipher state continues across the fit split.
Report exact character vs separator counts, not348character predictions if
some reserved cells are separators.

Fresh diagnostics: two keys/passages per EN/FI mode, seeds355001..004. Use known
cached prose final20%, fixed offsets10000/13000, matching nine full shapes.
No text replacement/retry if unavailable. Allocate all81multiplier codes with
>=2per actual character, distributing remaining aliases by source counts;
distinct random multiplier pools. Generate uniform carrier choices. For the
same SIX panels containing actual0, replace one existing source-space with a
paragraph break chosen by the seeded RNG; use zero at that cell. This is an
explicit generative punctuation choice, not arbitrary source letter deletion.
Raw IV is random1..82. Keys/selectors are fresh; prose and model resources had
prior exposure. One mode passes only if BOTH first frozen maps recover>=90%
of its reserved nonseparator characters. No returned map is called historic.

Before fits: all82*81nonzero state/multiplier roundtrips, explicit separator
reset/forbiddenratio fixtures, and full physical fresh-source decode vs known
characters. Freeze source/key/normalized-model/helper/code/plan hashes.

If a mode passes, fit actual and ONE global raw-label permutation control that
fixes0and1, seed355201. It preserves every raw equality, copy, isomorph, position,
marker/reset1 location, count multiplicity, framing and no-double structure;
it disrupts the literal numeric ratios. Same eight-start budget and training
selection. Invariants are not independent replications. One control is not a
null distribution/p-value; coherent full texts and frozen reserve behavior are
required, not a score advantage. Both languages are explicit hypotheses.

Budget maximum eight fits/16million nominal proposals,600seconds between-start
safety each, one framing and reset. If diagnostic fails, that mode's target and
control remain UNRUN; no new starts, alphabets, reset policies or markers after
outcomes. If transform is unencodable report the exact positions, no repair.
All actual data are preexposed: retrospective split, not blind discovery.
Independent checker reconstructs ratios by forward enumeration, normalizes LM
using Counters, checks every retained map/score/selection/decoded character and
marker, source keys, control invariants and hashes. Run verify.py then ledger.
