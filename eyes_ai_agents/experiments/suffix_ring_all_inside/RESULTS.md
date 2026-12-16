# A shared ring for the three inside-window alignments remains unresolved

Requiring both state symbols to lie inside their respective aligned
windows leaves 30, 31, and 32 input equalities in H1, H2, and H3.
Two exact encodings of these 93 joint constraints reached their
30-second limits without deciding feasibility.

| Encoding | Search began | Native wall | Branches | Conflicts |
|---|---:|---:|---:|---:|
| Deleted rank, modulo 82 | 0.45 s | 30.165 s | 501,460 | 28,869 |
| Centered difference, modulo 83 | 0.42 s | 30.186 s | 682,295 | 128,151 |

Each run used 16 workers and no key hints. Both full known-key
controls passed their fixed-rank checks in both encodings and an
independent physical replay. The deleted-rank calculation only
needs variables for the 70 labels in the retained triples. Its
distinct-rank assignments extend by placing the other 13 labels
into the unoccupied slots. Recomputing the centered residue
bounds from only the surviving ties gave no additional pair
restrictions. The earlier H3 orientation was omitted because
its boundary equality is absent here.

The witness from N932 establishes the feasibility of H3 alone
under this trim. The exclusions in N930 and N931 retain their
original boundary-tie assumptions. This joint test gives no
new witness or exclusion. All 1,036 cells of each dataset were
loaded, with raw0 external and raw[1:3) initializing the register.
All data were exposed, and the saved coordinates are zero-based,
header-inclusive and half-open. The independent audit rebuilt
the policy from the raw windows and checked the source replays
and solver logs. An audit-only field-name error was corrected
without rerunning either target solver.
