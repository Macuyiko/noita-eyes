# Symbolic four-parent search remains open

One encoding now covers every rooted three-slot tree with up to four
parent pairs, while keeping an arbitrary 83-card E2 entry deck.
Each named pair selects either the spare slot or a slot of an earlier
named pair. Every rooted tree of this size admits such numbering.
Unused parent roles can be filled by promoting leaves, preserving
the cap of 37 unnamed pairs and the same 41-input physical chart.
The two mirrored networks use the same global attachment choices.

The pinned control recovers a valid full replay and the generating
backbone [0,0,1,3] without pinning the backbone. It has all 115 cells
and 30 H1 ties. The earlier local-name bug in the prototype stopped
at the tiny preflight before invoking a solver. After correction,
both pinned and exhaustive controls pass. Independent tiny audits
enumerate all 105 topologically numbered four-parent charts plus an
anonymous leaf. The full case audit regenerates every formula,
verifies each returned model clause, and decodes the pinned witness
in both directions.

| Case | PaInleSS verdict | Elapsed |
| --- | --- | --- |
| Known pinned plant | SAT | 10.25 s |
| Blind plant | UNKNOWN | 105.65 s |
| Actual E2 | UNKNOWN | 105.62 s |

All twelve Kissat workers searched on both blind runs. The actual
target has 213,192 variables and 2,454,227 clauses. There is no
four-parent exclusion or body replay from this trial. Coordinates
E2 [3:118) and H1 [41:71) ↔ [76:106), zero-based, header-inclusive
and half-open, with all 1,036 corpus cells exposed. No common reset,
other ties, historical plaintext or key.
