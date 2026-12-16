# Full-body ties with the fixed one-parent three-slot recipe

The fixed N977 recipe can replay three complete planted panels with
all 63 proposed cross-panel equalities while learning the words and
independent entry decks from the ciphertext alone. On the Eyes panels,
the same joint fit reaches search and returns UNKNOWN. The proposed
cross-panel equalities remain open for this recipe.

| Group | Body cells | Input ties | CP pinned | CP blind plant | CP Eyes |
| --- | ---: | ---: | --- | --- | --- |
| E2 | 115 | 30 | Feasible | UNKNOWN, 60.71 s | Unrun |
| E4, E5, W4 | 344 | 63 | Feasible | Feasible, 38.22 s | UNKNOWN, 62.31 s |

The control seeds were fixed at 978000 and 978001. Pinned runs supply
the source input words. Blind feasibility permits any valid replay
with all designated ties and allows within-pool input renaming. It
does not require the planted key or word to be recovered uniquely.
The three 16-worker CP runs entered search at 5.75, 16.48, and 14.40 s
respectively. The planned 60 s limits are native parameter values.
The first pinned E2 formula solved but extraction stopped because the
recipe-slot iterators deferred their loop variable. The archived
initial log is retained. Materializing these lists fixed extraction
before any blind run, with unchanged constraints and planted source.

## PaInleSS on a different encoding of the same E2 constraint

The Boolean network uses one-hot next emission times and Boolean
paths through next-use arcs. All 539,400 clauses of the pinned CNF
passed an independent assignment audit and the decoded witness
replays all 115 cells with all 30 ties. Exhaustive physical projection
checks agreed on all 468 tiny cases across three pool compositions and
three repeat window pairs. The unpinned 539,170-clause CNF returned
UNKNOWN after 60.61 s elapsed. All sixteen Kissat workers recorded
positive conflicts and decisions. They launched at 2.28 s native.
Actual E2 was left unrun under the frozen capability gate.

Full 1,036-cell corpus loaded and previously exposed. Body coordinates
are zero-based, header-inclusive, half-open and start at raw 3.
No crib, language, common reset, reserve forecast, verified exclusion,
or historical key claim. N977's independent body replays remain valid.
Input, recipe, receipt, CNF, and log digests are archived with the runs.

- CP plan and audit: [PLAN.md](PLAN.md), [audit.json](audit.json)
- Boolean plan and audit: [BOOLEAN_PLAN.md](BOOLEAN_PLAN.md), [audit_boolean.json](audit_boolean.json)
