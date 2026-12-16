# N1515: Alignment-Free $P_0$-Independent Petri `D3-S` `OMIT_PREV` (`CIRC` & `LIN`) and `ROT_THEN_LIN_SLIDE` (`39,840` Pairs — `100.00%` Exact NO in `7.1s`)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism (all 9 panel bodies `[1:]` + corpus prefix/isomorph ties, arbitrary $P_0 \in S_{83}$, zero alignment/crib assumptions):**
  1. **`D3-S OMIT_PREV` (`CIRC_SLIDE` & `LIN_SLIDE`):** Emit $c = P[q]$ where $q \in \{p, p+1\}$ (`OMIT_PREV`, sound dilated $|q_a - q_b| \le 1$ tie propagation), remove card at $q$, re-insert at $(q + d) \bmod 83$ (circular arc shift vs linear `pop/insert`), then rotate by $R^s$.
  2. **`D3-S ROT_THEN_LIN_SLIDE` (Plain):** Emit $c = P[p]$, rotate by $R^s$ **first** (moving $p \to p' = (p-s)\bmod 83$), then linear `pop(p'); insert((p'+d)%83)` (note: `CIRC_SLIDE` commutes with $R^s$, so only linear slide is distinct from `N1507`).
- **Scope:** All $d \in [2..81] \times s \in [0..82] = 6,640$ pairs $\times$ `K=27` & `K=37` across all 3 variants = `39,840` pairs (Stage 1 exact iterative 1-card forward-backward propagation + singleton elimination + 83-slot bipartite matching).
- **Script:** `r3_d3s_omit_and_rotslide.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$, 9-Panel Tie-Consistent)
All 3 planted arbitrary-$P_0$ calibrations survived Stage 1 before the sweep:
- `CIRC_OMIT` (`d=17, s=14, K=27`): `stage1=2`
- `LIN_OMIT` (`d=17, s=14, K=27`): `stage1=2`
- `ROT_THEN_LIN` (`d=17, s=35, K=27`): `stage1=2`

## Results (`7.1s` wall time)
| Slice | Scope | Pairs | Exact NO | Surv | Time |
|---|---|---:|---:|---:|---:|
| `D3S_CIRC_OMIT_K27` | $d \in [2..81] \times s \in [0..82]$, `K=27` | 6,640 | **6,640 (100.00%)** | 0 | 0.4s |
| `D3S_LIN_OMIT_K27` | $d \in [2..81] \times s \in [0..82]$, `K=27` | 6,640 | **6,640 (100.00%)** | 0 | 0.8s |
| `D3S_ROT_LIN_K27` | $d \in [2..81] \times s \in [0..82]$, `K=27` | 6,640 | **6,640 (100.00%)** | 0 | 0.7s |
| `D3S_CIRC_OMIT_K37` | $d \in [2..81] \times s \in [0..82]$, `K=37` | 6,640 | **6,640 (100.00%)** | 0 | 0.9s |
| `D3S_LIN_OMIT_K37` | $d \in [2..81] \times s \in [0..82]$, `K=37` | 6,640 | **6,640 (100.00%)** | 0 | 2.3s |
| `D3S_ROT_LIN_K37` | $d \in [2..81] \times s \in [0..82]$, `K=37` | 6,640 | **6,640 (100.00%)** | 0 | 1.9s |
| **TOTAL** | **All 6 slices** | **39,840** | **39,840 (100.00%)** | **0** | **7.1s** |

## Exact Exclusion Scope & Limitations
- **Excluded (0 survivors, arbitrary $P_0 \in S_{83}$):** All `39,840` $(d, s)$ pairs for `D3-S` `OMIT_PREV` (`CIRC` & `LIN`) and `ROT_THEN_LIN_SLIDE` at `K=27` and `K=37`. Together with `N1507`, every relative single-card slide `pop(p)->(p+d)%83` (Plain, `OMIT_PREV`, circular, linear, before/after `R^s`) is 100% excluded through `K=37`.
- **Outside scope:** `K > 37`, non-cyclic base steps $U_0 \neq R^s$, and `D3-S + B` hybrids with a separate space shuffle.
