# N829: whole-message cancelling-digraph wheel screen

Frozen before target evaluation. N828 supplies a simpler derived cipher: every
plaintext symbol chooses input heads[a,a+S mod83], both in the read window.
The swaps cancel, so every encoded symbol emits TWO ciphertext cards and advances
the deck only by right2S. This is a distinct paired-output subset, not the general
one-output Naugam model. D33/S8/K41 has33macro symbols; D37/S4/K41 has37. No26-letter
or language prior. Individual Naugam steps remain reversible.

Necessary invariant for ALL D1..82, rotations and valid head alphabets: the second
output of each macro is P(first), where P maps each card to the card D slots
ahead in the original deck. Since83 is prime, P is one83-cycle. Pure rotations
preserve this neighbour map. This is independent of the83! initial key. D0 would
emit equal pairs, already incompatible with the observed lack of doubles.

Generous whole-message framing relaxation: independently choose pairing starts
at raw0 or raw1 for every panel, pair ALL remaining consecutive cells, permit at
most one unmatched final cell. Record every omitted boundary position explicitly.
No dropped interior symbols or variable framing. Load all1036 corpus cells.
Test both alignments locally per panel even allowing independent P per message;
then all512 global phase combinations with one common P. Failure of the weaker
partial-function condition is already a sufficient rejection; prioritize explicit
same-first/different-second certificates, then incoming collisions/short cycles.

Question/falsifier: can ANY boundary-alignment choice admit a fixed83-cycle P?
An explicit contradictory edge pair or proper short cycle rejects only this
macro/static-neighbour model and framing scope. It does not exclude arbitrary
two-output codebooks, occasional cancelling digraphs, general Naugam, extra
internal separators, homophones or independent per-output permutation updates.
No solver, plaintext fitting or word-equality policy.

Preflight: all8465partial functions on3/4/5labels versus exhaustive single-cycle
completions, plus explicit conflicting duplicate-edge tests. Two fresh full
physical positive sources829000/1 using D33/S8/K41 and D37/S4/K41, shared random
decks, uniform allowed macro inputs and raw lengths matching the corpus. Panel
pairing start is panel_index mod2, optional trailing physical single input if
needed; first unpaired header is external and distinct from the first body card.
No coverage filtering/resampling. Known P and all real macros must pass.

Negative control: in the first positive source choose the lexicographically first
two paired second-output cells whose first labels differ and both repeat elsewhere
in that panel. Swap these second outputs, requiring no adjacent doubles after
the swap. This preserves panel lengths, full symbol counts, first-half positions
and all other pairs, but must break the declared fixed-map framing. No search
over negative-control scores; finite selection rule frozen here. Preserve its
literal certificate. Actual and controls get the identical18local+512global tests.

All data previously exposed. No statistical p-value, independent replication or
forecast claim; these are exact necessary-condition certificates. Budget60s per
producer/check, exhaustive finite graph scans, no UNKNOWN as exclusion. Independent
auditor regenerates/replays sources, checks every certificate against raw cells,
all512phase choices, count-preserving mutation, input/key/code/result hashes and
exact stated family. Record concise ledger and verify baseline.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open; a paired edge at i is
raw[i:i+2). Boundary omissions are explicitly named framing hypotheses, not
silently truncated or substituted analysis data.
