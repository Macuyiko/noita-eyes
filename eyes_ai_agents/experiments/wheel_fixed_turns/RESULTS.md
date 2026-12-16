# A common wheel order rejects all 26 saved Eyes turn traces

Every N1195 turn trace fails the common wheel test well before the end
of the panels. Across the first two thirds of each panel, a trace gives
each ciphertext label a set of possible starting ranks. Intersect those
sets across all occurrences and panels. The 26 saved Eyes traces leave
between **66 and 81 labels** with no possible rank, even before applying
the fixed direction table or requiring distinct ranks.

The earlier projection constrained repeats only within each panel. It
could therefore accept traces that could not share one physical wheel.
The [audit](audit.json) includes two- or three-read certificates for
all 1,943 empty geometric domains. For example, at width 37, step 37,
and reset before raw 1, the saved trace puts E1 raw 3 and W2 raw 13
in incompatible windows for label 48. The exclusions concern the saved
traces. Other traces can satisfy the same repeat-gap projection.

## What supplied turns reveal on controls

With true turns supplied on the first two thirds of each panel, all 26
planted ciphers yielded an exactly replayable key. The solver picked one
rank for each label and enforced agreement with a single direction table.
Only two controls had a unique chart on the observed labels. Frozen keys
matched all reserve input slots in six controls. Across the 26 controls,
the number of correct reserve slots ranged from 159 to 348. This measures
synthetic recovery with oracle turns supplied only on the fit segment.
[Conditioned results](result.json)

## Searching without supplied turns

The bounded-phase solver keeps a single rank for each label from the
start, plus the shared direction table. It found one common physical
key for the first 24 cells of all nine Eyes panels in each tested setting.

| Width | Step magnitude | Reset before | Depth 24 | First frozen failure, raw | Depth 42 |
|---:|---:|---:|---|---:|---|
| 27 | 30 | 0 | 216-cell fit | 24 | Plant capped, Eyes unrun |
| 37 | 37 | 1 | 216-cell fit | 25 | Plant capped, Eyes unrun |

The depth-42 controls reached active search at 2.59 and 2.72 seconds.
Both came back UNKNOWN at the configured 30-second limit. The separate
direct search started from the width-37 depth-24 key and improved its
depth-28 plant loss from 12 to 6 after 640,000 proposals. A zero would
have been a physical fit. The matching target search was left unrun.
[Bounded solver receipt](residue.json) · [Direct search receipt](path.json)

All 1,036 cells were loaded from `data/corpus.json`. Target data were
previously exposed. Coordinates are zero-based and header-inclusive.
Independent physical replay, 84 exhaustive tiny search cases, and 96
bitset differential tests checked the encoding, saved keys and scores.
The fits provide no plaintext or historical key.
