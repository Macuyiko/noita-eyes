# All 3,321 Solitaire/Pontifex Triple-Cuts and 3,136 Disjoint C++ std::swap_ranges Block Swaps as B (813,582 Rules) (N1297)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Distinct from `N1281` (`std::rotate(a,b,c)` swaps two *adjacent* blocks) and completing `N1250`'s small triple-cut sample, this sweep exhaustively tests:
  1. **All `C(82, 2) = 3,321` Solitaire/Pontifex triple-cuts:** `P[b:83] + P[a:b] + P[0:a]` (`0 < a < b < 83`, swapping disjoint top and bottom packets of arbitrary sizes around a fixed middle).
  2. **`3,136` disjoint 2-block swaps (C++ `std::swap_ranges(a, a+L, b)`):** `L in 9..41` (`2*L >= 18`, satisfying `N1066 >= 17` moved cards) across prefix-disjoint (`a=0, b > L`), suffix-disjoint (`b=83-L, a+L < b`), and slot-0-fixing (`a=1, b > L+1`) cuts.
- **Total Unique Non-Cyclic `B` Perms:** `6,457` (`3,321 TRIPLE_CUT` + `3,136 SWAP_RANGES`).
- **Mandatory Planted Calibration:**
  - Arbitrary unknown `P_0 in S_83` with `TRIPLE_19_61` + `s = 35` (`Plain K = 27`): recovered **`status = 1`** in `124` nodes.
- **Results (`813,582` arbitrary-deck rules, `2,091.74s` on 24 threads; automatic strict 4-map + 1-to-1 + `W1[63:93)` replay verification on all loose hits):**

| Regime | Rules | Loose NO | Loose SAT | Strict SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TC_SWP_OMIT_K27_V22` (`22` viable `s`) | 142,054 | 142,054 | 0 | 0 | 0 | 265.08s |
| `TC_SWP_OMIT_K37_V22` (`22` viable `s`) | 142,054 | 141,978 | 76 | **0** (all 76 refuted `st=0`) | 0 | 1,544.21s |
| `TC_SWP_PLAIN_K27_ALL82` (`all 82 s`) | 529,474 | 529,474 | 0 | 0 | 0 | 282.45s |
| **Total** | **813,582** | **813,506** | **76** | **0** | **0** | **2,091.74s** |

- **Exact Exclusion Scope:** All `813,582 / 813,582` listed Solitaire triple-cut and disjoint `std::swap_ranges` right-action R3 rules with arbitrary unknown `P_0 in S_83` are strictly proven `NO` (`0 SAT`, `0 CAP`) under Cluster-1 alignments and prose spacing (`no_adj`, `maxw = 12`).
- **Revisit Condition:** Reopen only for interior disjoint swaps with `a >= 2` and `b + L < 83`, non-viable `OMIT_PREV` strides, `K > 37`, or unknown arbitrary `B in S_83`.
