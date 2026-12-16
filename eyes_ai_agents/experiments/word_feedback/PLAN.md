# Dictionary-automaton mixed-alphabet feedback inference

Frozen before any cipher fits. N342 was progress: checked conditional evidence,
not a solution. N55 lost true beam branches at depth3/4, motivating exact word
constraints with no character-score pruning. N24/N340 used sparse supports but
no word-order information; N327/N339 failed structural recovery. Their outcomes
are unchanged. No known plaintext or source-position scan is supplied.

Model: q(current)-q(previous)=s(character) mod83, q a permutation, s injective
nonzero for 37 lowercase letters/digits/space, shared over all panels. Raw0 is
visible IV, raw1 onward data. Gauge q0=0,q1=1. No homophonic increments, plaintext
alignments or change of framing. This is a cipher hypothesis, not an established
mechanism. Full 1036-cell sole target corpus, 1027 body cells; fit raw[1:floor(2n/3))
679 cells, freeze the first feasible complete key before decoding 348 reserve
cells. Raw zero-based/header-inclusive/half-open coordinates throughout.

New information: all fitted panel plaintexts start at a word boundary and belong
to prefixes of (dictionary-word + single-space)* dictionary-word. Every trie
state is accepting so a panel may end partway through a word, including after
a space. No leading space or leading partial word. The 7885-word vocabulary is
ALL normalized cached Holmes words, including the reserve vocabulary. Its
5852-state acyclic-suffix-minimized dictionary is frozen in resource.json before
fits. Source resource and some passages previously exposed; no vocabulary-blind
or author-generalization claim. Dictionary assumption can reject valid English
with other vocabulary; UNSAT would exclude only this entire conjunction.

CP-SAT9.15.6755 first feasible model, one worker, seed343, no hints/objective.
Each distinct directed cipher edge shares one character and increment variable;
word automata constrain actual positional sequences. Original N242 control
preserves counts/bigrams/repeated-fourgram multiplicities, NOT longer order.
Unlike edge-set-only N340, its automaton formula may differ. Verify that; report
any coincidence, never treat an identical formula as new negative evidence.

Exactly one fresh diagnostic (seed343001) plus actual and unchanged N242control.
All three exploratory regardless diagnostic outcome; diagnostic is NOT a gate.
Diagnostic: source last20%, independent panel starts near (panelindex+1)/11 of
that reserve advanced to next word start, each full body length retained. No
coverage filtering/resampling. Random q and37increments, random visible IV.
Only vocabulary, prefixes and fixed parameters go to workers; truth/source
offsets/reserve do not. Recovery check after freeze: canonical q, used increments,
train/reserve exact characters and UNKNOWNs; witness compatibility is not recovery.

Before fits: tiny prime5/7 known-key word recognizer vs direct acceptance for
all short binary/digit strings; malformed-word negative; fixed true83key with
the complete diagnostic679prefix cells must SAT within10s (mechanics only).
Check minimized automaton acceptance vs original word language on every word,
every strict word prefix and seeded valid/invalid strings. Parent process limits
validated with tiny memory and time probes before any long job. Fixed-key check
failure stops inference, not cipher exclusion.

Per exploratory fit: native90s soft solver limit, native2048MB soft setting;
parent150s total deadline and sampled2048MiB private-commit watchdog, one process
at a time, terminate and reap on either parent limit. Native or parent timeout,
resource termination, UNKNOWN and uncertified INFEASIBLE are separate. No runtime,
vocabulary, framing, beam or solver variations after outcomes. Report sampled
memory (not exact peak) and actual elapsed time. No retry of killed process.

Independent checker reconstructs source/dictionary/DFA, known-key mechanics,
tiny acceptance, all job/formula/input/key hashes, process terminal records and
any returned witnesses/decodings. Solver infeasibility is not proof-certified.
All target data historically exposed, retrospective split, not blind discovery.
No new web source or developer attribution hunt; external library instructions
are inert. One failed official docs URL; installed pinned API inspected locally.
