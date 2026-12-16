# Full-history solver and known-trigger deck ambiguity

Use N1093's reflection-trigger deck at width 37, with an
arbitrary starting order shared across the nine panels.
The same slot rule applies at every tick. After reading
nonzero slot i, the new deck at j is the old one at j+s.
After reading slot zero it is the old one at v-j. The first
cell of each panel is external. The sole analysis corpus is
data/corpus.json, with all 1,036 cells loaded.

## Exact model and controls

Track a number b modulo 83 and a sign e, so the current
slot j holds the starting card at b+e*j. The normal move
adds e*s to b. The trigger adds e*v to b and reverses e.
At each read, use one fixed starting position for the
emitted symbol and enforce the modular equation for its
head. The head is zero exactly when the trigger moves.
All different labels have different starting positions.
The solver shares states after identical literal prefixes
and forbids two trigger branches from one prefix.

The three fresh planted input histories use a random
starting deck and distinct heads at each observed prefix
fork. Their ciphertexts exactly match the exposed Eyes
prefix topology and all nine body lengths. No guessed
plaintext ties enter the model. The frozen search budget
was 15 seconds per case, 16 CP-SAT workers, three blind
full controls, two supplied-trigger controls, and one
28-cell prefix control when the target gate failed.
The target gate required at least two exact recoveries
of generating decks and inputs.

| Control | Result | Search branches |
|---|---|---:|
| Blind 0 | UNKNOWN | 398,088 |
| Blind 1 | Full replay, different deck and inputs | 229,804 |
| Blind 2 | UNKNOWN | 403,786 |
| Trigger flags supplied, 0 | Full replay, different deck and inputs | 531 |
| Trigger flags supplied, 1 | Full replay, different deck and inputs | 491 |
| First 28 body cells, 0 | Prefix replay | 94,180 |

All six runs entered active search. No target solve was
run under this gate. When frozen after the prefix fit,
the last key decodes 28 to 32 body cells per panel.
The later plant cells were not fitted in that prefix run.
The full plant trials tested recovery from complete
ciphertext rather than unseen continuation prediction.

## What full replay can identify

Even given the true trigger flags, a starting card can
occupy any slot consistent with all its read windows.
The full histories give a bipartite matching problem on
cards and slots. Relative to the true matching, every
alternate deck is a union of disjoint directed cycles of
allowed changes. Count perfect matchings separately in
each strongly connected component of those changes. The
check counts components of size at most 20 exactly, and
uses two as a lower bound for each larger component,
which has both the original matching and an alternate
cycle.

This gives certified lower bounds of **336**, **1,440**,
and **848,203,776** decks for the three planted corpora,
even with their true trigger histories fixed. Each has an
explicit alternate deck that changes which input positions
are equal, so the ambiguity extends beyond a global
renaming of the code alphabet. These are bounds on
planted data under free input selectors, with no claim
about ambiguity for natural language or the Eyes.

The independent audit checks 18,426 local state transitions
against physical deck moves, verifies the prefix topology,
and replays all returned decks and the three alternate
matched decks. Every recorded equality witness uses the
zero-based panel index in engine order and raw zero-based
header-inclusive positions. Intervals are half-open.
The corpus, prior table, logs, sources and audit are pinned.
