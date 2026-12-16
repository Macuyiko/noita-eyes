# Direct selector equalities: no recovered layout

Append 720 bit equalities (1440 binary clauses, no new variables) to each exact
N769 formula, coupling current 3-of-9 selections for all 80 command pairs in
the retained word hypotheses 0/2/3. The N769 local heads remain independent;
this is a necessary relaxation, not a complete physical encoding. See PLAN.md
for the frozen model, controls, recovery check and budget. All data were exposed;
no plaintext or untouched prediction claim is made.

| Case | Status | Native seconds | Logged conflicts |
|---|---|---:|---:|
| source0 | UNKNOWN | 100.461 | 299461 |
| actual | UNKNOWN | 100.663 | 397829 |
| source1 | UNKNOWN | 100.886 | 397827 |

Each run used CryptoMiniSat 5.18.0 with 16 threads and a 100-second native
budget, one call per case. All exited normally; none hit the parent watchdog.
The positive conflict counts confirm actual search. No SAT layout was returned,
so no full physical replay was reached. Source recovery failed at this budget;
the target UNKNOWN excludes nothing. Do not interpret the extra equalities as
validating the hypothesized plaintext words.

The independent audit verifies exact identity of every inherited clause, all
1440 added clauses, their 80 coordinate pairs and variable indexing, and all
2072 source cells against the known physical sources. Base-witness retention
inherits the pinned N769 formula audit. Source assignments were not search hints.
Input/code/formula/result hashes are in the manifest, per-case results and audit.
Coordinates are zero-based, header-inclusive, half-open; the sole target corpus
is data/corpus.json with all 1036 cells. N769 remains unchanged.
