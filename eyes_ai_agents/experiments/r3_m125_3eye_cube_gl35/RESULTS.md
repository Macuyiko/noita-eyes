# M = 125 (5x5x5) 3-Eye Trigram Cube GL(3,5) / S_5 Algebraic Right-Action R3 Sweep (N1289)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Each Noita eye glyph is a 3-trigram quinary vector `(d0, d1, d2) in F_5^3` (`M = 125` states, `83` visible in corpus). `N1278` tested only `16` generic `125`-card shuffles with `R_125^s`; it never tested `F_5^3` / `GL(3,5)` / `S_5` 3-eye algebraic permutations acting on the `5 x 5 x 5` cube (which remain completely hidden behind an arbitrary unknown outer permutation `P_0 in S_125`).
- **Scope (`456` unique `F_5^3` cube `B` perms x all `124` shifts `R_125^s` = `56,544` rules/regime, `169,632` total):**
  - All `5` non-identity digit-position permutations of `(d0, d1, d2)`.
  - All `119` non-identity `S_5` eye-direction permutations applied uniformly to all 3 digits.
  - All `63` non-identity diagonal scalings `(a*d0, b*d1, c*d2) mod 5`.
  - Elementary `GL(3, 5)` shears `d_i += k*d_j mod 5`, pairwise shear compositions, twisted companion rolls `(d1, d2, d0 + k*d1 + m*d2) mod 5`, and `5x5` slice twists.
  - Exact 128-bit (`2 x uint64`) arbitrary-deck (`S_125`) Cluster-1 solver (`solve_M_rule`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `maxw = 12`, `300,000` node cap).
- **Mandatory Planted Calibration:**
  - Arbitrary `P_0 in S_125` with `Z5_123` + `COMP_ROL_1_2` (`K = 27`): recovered `status = 1`, `143,831` nodes, `3,536` leaves (`15.39s`).
- **Results (`80.52s` total on 24 threads):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `M125_R125_CUBE_PL27` (`Plain K=27`) | 56,544 | 56,522 | 0 | 22 | 26.84s |
| `M125_R125_CUBE_PL37` (`Plain K=37`) | 56,544 | 56,440 | 0 | 104 | 23.67s |
| `M125_R125_CUBE_OM27` (`OMIT_PREV K=27`) | 56,544 | 56,378 | 0 | 166 | 30.01s |
| **Total** | **169,632** | **169,340** | **0** | **292** | **80.52s** |

- *(Note: the follow-up order-5 `Z_5^3` vector-shift `U_0` batch was cancelled before completion due to order-5 cap saturation and is NOT excluded here.)*
- **Exact Exclusion Scope:** Excludes all `169,340` solved (`0 SAT`) `M = 125` `R_125^s` x `456` `F_5^3 / GL(3,5) / S_5` 3-eye cube right-action R3 rules with arbitrary unknown `P_0 in S_125` under Cluster-1 alignments and prose spacing (`292 CAP` remain unresolved).
- **Revisit Condition:** Reopen for `292 CAP` rules, `Z_5^3` order-5 `U_0` shifts (after lag-5 check), non-listed `GL(3, 5)` elements, or unknown arbitrary `B in S_125`.
