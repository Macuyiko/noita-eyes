# Extended Commuting 3-Class XGAK Sweep (20 New (s_c, s_v) Relations, Finnish 8-Vowel, Halves, Parity; 49,856 Rules) (N1299)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Under commuting 3-Class XGAK (`space -> B`, letter class A `-> R^{s_1}`, letter class B `-> R^{s_2}`), two 4-letter diff words re-synchronize automatically whenever they share the same class count (`~36%` vs `7.8%` non-commuting), while breaking Plain `R^s` short-lag autocorrelation and evading all single-stride `B`-independent `P_0` screens. Extends `N1260` (`6` English 5-vowel relations) to `20` new multiplicative/additive `(s_c, s_v)` relations plus Finnish 8-vowel (`K = 29`), alphabet-halves (`a..m / n..z`), and even/odd letter parity.
- **Solver:** Exact 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 commuting 3-gen solver (`run_3gen_batch`, bracketed `E1/W1` spaces, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `maxw = 12`, `300,000` node cap).
- **Mandatory Planted Calibration:**
  - Planted arbitrary `P_0 in S_83` with **Finnish 8-vowel (`K = 29`)** `s_c = 17, s_v = 51`, `MONGEAN_0`: recovered **`status = 1`** in `11,222` nodes (`445` leaves).
- **Results (`49,856` rules across `16` flagship `B` x `82` strides, `1,168.35s` on 24 threads):**

| Family | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `ENG5V_NEW20_RELS` (`20` new `(s_c, s_v)` ratios `3x..10x, 41x, 42x, -2x, -3x` & offsets `+2..+41`) | 26,240 | 26,191 | 0 | 49 | 664.98s |
| `FINNISH_8V_CORE6` (`{a,e,i,o,u,y,ä,ö}`, `K=29`, `6` core relations) | 7,872 | 7,564 | 0 | 308 | 233.25s |
| `ALPH_HALVES_CORE6` (`a..m` vs `n..z` vs `space`, `6` core relations) | 7,872 | 7,864 | 0 | 8 | 143.07s |
| `PARITY_EVEN_CORE6` (`even` vs `odd` vs `space`, `6` core relations) | 7,872 | 7,871 | 0 | 1 | 127.05s |
| **Total** | **49,856** | **49,490** | **0** | **366** | **1,168.35s** |

- **Exact Exclusion Scope:** Excludes all `49,490` solved (`0 SAT`) commuting 3-Class XGAK rules across the listed 4 families and `16` flagship shuffles with arbitrary unknown `P_0 in S_83` (`366 CAP` remain unresolved).
- **Revisit Condition:** Reopen for `366 CAP` rules, arbitrary uncoupled `(s_1, s_2)` pairs not in the 26 tested relations, `OMIT_PREV` commuting 3-Class, or unknown arbitrary `B in S_83`.
