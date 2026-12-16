# XGAK historical equality policies: exact necessary closure

User asks how constrained the old full-equality XGAK problem is. Pause the
not-yet-run BPE assignment experiment for this question. No old code execution,
new solver fit, or changes to prior policies. Use sole canonical corpus and
only equality lists from the three hash-pinned legacy JSON files referenced
by the J3 preregistration. The first policy was built from a masked fixture;
use its listed groups unchanged on the full corpus, do not extend missing links.

Model: raw[0] external, distinct cards, fixed injective read heads, fixed
per-input permutation, arbitrary independent initial decks. For each state t
and card x, represent the unknown slot by one variable. Forced equal input
imposes equal slots for the emitted cards; any same-slot correspondence between
the two decks must transport both directions across that common update. Close
these equalities, including new forced equal inputs when observed head slots
coincide. A same-state slot collision proves impossibility under these premises.
No collision is only necessary compatibility, not a witness.

Report original/closed equality class counts, head incompatibilities from
distinct cards in one state, and a certified greedy clique lower bound; never
interpret these counts as key counts. Fixed 128 sweeps safety => UNKNOWN.
Check three known 13-card seven-head physical fixtures with arbitrary initial
decks, a deliberate same-word contradiction, and the separately named
H2/H4 joined-word hypothesis as a diagnostic, never replace the legacy policy.
Verify terminal transport and collision/clique certificates by independently
replaying each recorded union justification. No statistical claims or holdout:
all target data exposed and logical implications only. Raw 0-based,
header-inclusive, half-open; current 1036 cells kept. Record hashes and ledger.
