# Exact deck matching from a compact trigger search

Test the R3 common starting deck, fixed rotation on a nonzero input and fixed alternate shuffle on input zero. First symbols external. All tests use data/corpus.json as the sole analysis corpus. The body scope is 1,027 cells for the full pilot or the first 28 cells of every panel for the proof cases. All target cells had prior exposure. No language assumptions or proposed equalities.

Represent each distinct ciphertext-prefix edge by one Boolean trigger choice. Seed the solver with exact seven-cell schedule incompatibilities. Given a candidate schedule, the slot trajectories are known. Each ciphertext label supplies a family of required initial-slot sets, and perfect matching is equivalent to a common starting deck. If matching fails, add a clause for incompatible repeat reads or a Hall deficiency. A repeat cut requires only the trigger choices between the reads, or since their last common ancestor across panels. For a within-panel repeat, remove any decisions whose reintroduction as freely optional moves still leaves the position domains disjoint. For a Hall conflict, drop any occurrence demands whose removal preserves the corresponding label domain. None of these constraints assumes frequency or placement of spaces.

| Trigger | Rotation stride | Width ruled out through | Consequence at maximum |
|---|---:|---:|---|
| Tail reversal | 23 | 23 | Fully excluded at this stride |
| Faro | 42 | 14 | Wider windows open |
| Mongean | 13 | 13 | Fully excluded at this stride |
| Inversion | 22 | 14 | Wider windows open |

All four final exclusions are corroborated by separate explicit card-track CNFs generated from the raw corpus, with no learned schedule clauses. CaDiCaL proof logs passed drat-trim. The audit regenerates every saved certificate formula. A further seven lower-width proof logs pass. This leaves 184 maximal settings unresolved in the earlier grid. The full-body and width-37 short-prefix blind pilot runs at stride 37 did not produce physical keys by their schedule caps.

At 28 cells and the narrowed width, three of four planted controls produced a physical prefix deck without any supplied schedule. They exactly match the planted trigger choices within the fitted cells and return different charts. A fourth planted control reaches its cap. In separate width-37 controls, revealing the first 14 or 22 trigger decisions per panel produces a fitted 28-cell key, with eight and six trigger errors respectively outside the supplied prefix. The audit independently checks the recovered chart and physical replay. No synthetic prefix fit is treated as original key recovery or full held-out decoding.

The initial implementation referenced the wrong edge attribute. A further exploratory launch retained a hardcoded width 37 and thus did not implement its requested narrow cases. Those trials are outside the evidence table. The final proof cases use explicit width arguments and regenerated formulas. Raw coordinates zero-based header-inclusive half-open. Source, input and proof hashes are recorded.
