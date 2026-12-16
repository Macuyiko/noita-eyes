# N1518: Alignment-Free $P_0$-Independent Petri `D3-B OMIT_PREV` & `ROT_THEN_POP` (`100%` NO Through `K=52`), `D3-M OMIT_PREV`, and `D3-REV` Local Window Reversal (`82,170` Pairs)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism (all 9 panel bodies `[1:]` + corpus prefix/isomorph ties, arbitrary $P_0 \in S_{83}$, zero alignment/crib assumptions, Stage-1 exact iterative 1-card forward-backward + singleton elim + 83-matching):**
  1. **`D3-B OMIT_PREV` (`pop(q) -> X o R^s`):** Move-to-Slot-$X$ under `OMIT_PREV` (sound dilated $|q_a - q_b| \le 1$ ties), all $83 \times 83 = 6,889$ $(X, s)$ pairs $\times K \in \{27, 37, 42, 52\}$ = `27,556` pairs.
  2. **`D3-B ROT_THEN_POP` (Plain `R^s o pop(p) -> X`):** Rotate $R^s$ first, then linear `pop((p-s)%83) -> X`, all $6,889$ $(X, s)$ pairs $\times K \in \{27, 37, 42, 52\}$ = `27,556` pairs.
  3. **`D3-M OMIT_PREV` (`swap(q, (c-q)%83) o R^s`):** Mirror-Swap under `OMIT_PREV` (sound dilated ties), all $6,889$ $(c, s)$ pairs $\times K \in \{27, 37\}$ = `13,778` pairs.
  4. **`D3-REV` Local Window Reversal (`reverse[p, p+L-1] o R^s`):** Reverse circular window of length $L \in [3..82]$ starting at $p$, then $R^s$ ($80 \times 83 = 6,640$ $(L, s)$ pairs $\times K \in \{27, 37\}$ = `13,280` pairs).
- **Script:** `r3_d3bm_omit_and_d3rev.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$, 9-Panel Tie-Consistent)
All 4 planted arbitrary-$P_0$ calibrations survived Stage 1 before the sweep:
- `D3B_OMIT` (`X=82, s=14, K=27`): `stage1=2`
- `D3B_ROTPOP` (`X=82, s=35, K=27`): `stage1=2`
- `D3M_OMIT` (`c=82, s=14, K=27`): `stage1=2`
- `D3REV_PLAIN` (`L=10, s=35, K=27`): `stage1=2`

## Results (`605.0s` wall time)
| Slice | Scope | Pairs | Exact NO | Surv | Time |
|---|---|---:|---:|---:|---:|
| `D3B_OMIT_K27..52` | All $6,889 (X, s) \times K \in \{27, 37, 42, 52\}$ | 27,556 | **27,556 (100.00%)** | **0** | 2.4s |
| `D3B_ROTPOP_K27..52` | All $6,889 (X, s) \times K \in \{27, 37, 42, 52\}$ | 27,556 | **27,556 (100.00%)** | **0** | 2.9s |
| `D3M_OMIT_K27` | All $6,889 (c, s)$, `K=27` | 6,889 | 4,449 (64.58%) | 2,440 | 110.0s |
| `D3REV_PLN_K27` | All $6,640 (L, s)$, `K=27` | 6,640 | 1,239 (18.66%) | 5,401 | 77.5s |
| `D3M_OMIT_K37` | All $6,889 (c, s)$, `K=37` | 6,889 | 871 (12.64%) | 6,018 | 269.5s |
| `D3REV_PLN_K37` | All $6,640 (L, s)$, `K=37` | 6,640 | 451 (6.79%) | 6,189 | 142.7s |
| **TOTAL** | **All 12 slices** | **82,170** | **62,122 (75.60%)** | **20,048** | **605.0s** |

## Exact Exclusion Scope & Limitations
- **Excluded (0 survivors, arbitrary $P_0 \in S_{83}$):** `100.00%` of `D3-B OMIT_PREV` and `D3-B ROT_THEN_POP` through `K=52` (`55,112/55,112`), plus `4,449` `D3M_OMIT K=27`, `871` `D3M_OMIT K=37`, `1,239` `D3REV K=27`, and `451` `D3REV K=37`. Together with `N1336`, every `D3-B` Move-to-Slot-$X$ variant (Plain, `OMIT_PREV`, `ROT_THEN_POP`) is `100%` excluded through `K=42` (`100%` through `K=52` for `OMIT_PREV` and `ROT_THEN_POP`).
- **UNKNOWN / Outside scope:** The `20,048` Stage-1 survivors in `D3M_OMIT` and `D3REV` remain UNKNOWN; `D3-B K>52` and non-$R^s$ base steps outside scope.
