# Experiment `r3_word_boundary_dual_shuffle_and_syl_broad_2c` (`N1786`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Three completely 0%-tested word-boundary / word-position dual-shuffle right-action 2-Class deck cipher families (arbitrary `P_0 in S_83`, exact Cluster-1 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, `K=27`, `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning, `cap=200k`):
  1. **Part 1 — 2-Shuffle Word-Initial Boundary Machine (`Space -> B_1, Word-Initial [wl==0] -> B_2, Interior -> R^s`):**
     - All `26 × 26 = 676` ordered pairs `(B_1, B_2)` from `NA26` × `10` core strides (`Plain` & `PRE-STEP`: `13,520` rules).
     - `(B, B), (B, B^{-1}), (B, R^{41} o B)` across all `300` `B300` (`NA26 + NC194 + NEW80`) × `10` core strides (`Plain` & `PRE-STEP`: `18,000` rules).
  2. **Part 2 — Word-Final Lookahead Machine (`Word-Final [p_{t+1}==0] -> B_2, Space -> B_1, Other -> R^s`):**
     - **Pure Word-Final Trigger (`Space -> R^{s_sp}`, `Word-Final -> B`):** `B300` × `10` strides × `4` `s_sp in {0, s, -s, 41}` (`12,000` rules) + all `3,297` `PRNG10` × `5` strides (`16,485` rules).
     - **Dual Word-Final + Space (`Space -> B_1, Word-Final -> B_2`):** all `26 × 26 = 676` `NA26` pairs × `10` strides (`6,760` rules) + `(B, B), (B, B^{-1})` across `B300` × `10` strides (`6,000` rules).
  3. **Part 3 — Interior Word-Position Dual-Shuffle (`Space -> B_1, wl == k_trig in {1, 2, 3} -> B_2, Other -> R^s`):**
     - `(B, B), (B, B^{-1}), (B, R^{41} o B)` across `B300` × `5` core strides × `k_trig in {1, 2, 3}` (`Plain` & `PRE-STEP`: `27,000` rules).
- **Calibrations (`4/4` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 WINIT_DUAL PLAIN` (`Space=M0, Word-Init=MK`) -> `status=1`
  - `CALIB2 WINIT_DUAL PRE` (`Space=M0, Word-Init=FI, PRE-STEP`) -> `status=1`
  - `CALIB3 WFINAL_PURE PLAIN` (`Word-Final=M0, Space=R^28`) -> `status=1`
  - `CALIB4 WL2_DUAL PLAIN` (`Space=M0, wl==2=M0^{-1}`) -> `status=1`

## Results (`193.8s` total)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `WINIT_NA26xNA26_10S_PL` | 6,760 | 6,760 | 100.00% | 0 | 0 | 31.8s |
| `WINIT_NA26xNA26_10S_PR` | 6,760 | 6,760 | 100.00% | 0 | 0 | 4.6s |
| `WINIT_B300_3REL_10S_PL` | 9,000 | 9,000 | 100.00% | 0 | 0 | 3.5s |
| `WINIT_B300_3REL_10S_PR` | 9,000 | 9,000 | 100.00% | 0 | 0 | 3.5s |
| `WFINAL_PURE_B300_10S_4SP` | 12,000 | 12,000 | 100.00% | 0 | 0 | 50.8s |
| `WFINAL_PURE_PRNG10_5S` | 16,485 | 16,485 | 100.00% | 0 | 0 | 4.7s |
| `WFINAL_DUAL_NA26xNA26_10S` | 6,760 | 6,760 | 100.00% | 0 | 0 | 3.6s |
| `WFINAL_DUAL_B300_2REL_10S` | 6,000 | 6,000 | 100.00% | 0 | 0 | 1.7s |
| `WPOS_K1_B300_3REL_5S_PL` | 4,500 | 4,500 | 100.00% | 0 | 0 | 3.0s |
| `WPOS_K1_B300_3REL_5S_PR` | 4,500 | 4,500 | 100.00% | 0 | 0 | 3.5s |
| `WPOS_K2_B300_3REL_5S_PL` | 4,500 | 4,500 | 100.00% | 0 | 0 | 4.7s |
| `WPOS_K2_B300_3REL_5S_PR` | 4,500 | 4,500 | 100.00% | 0 | 0 | 4.3s |
| `WPOS_K3_B300_3REL_5S_PL` | 4,500 | 4,500 | 100.00% | 0 | 0 | 5.0s |
| `WPOS_K3_B300_3REL_5S_PR` | 4,500 | 4,500 | 100.00% | 0 | 0 | 5.8s |
| **GRAND TOTAL** | **99,765** | **99,765** | **100.0000%** | **0** | **0** | **193.8s** |

## Interpretation & Limits
- **100.0000% exact exclusion (`0` `SAT`, `0` `CAP`)** across all `99,765` Word-Initial Dual-Shuffle, Word-Final Lookahead (Pure & Dual), and Interior Word-Position (`wl == 1, 2, 3`) Dual-Shuffle rules.
- **Reopen condition:** `k_trig >= 4`, `no_adj=False`, `K != 27`, `OMIT_PREV`, or arbitrary unstructured `(B_1, B_2)`.
- **Script:** `scratch/r3_word_boundary_dual_shuffle_and_syl_broad_2c.py`.
