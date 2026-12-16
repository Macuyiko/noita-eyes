# First-Ever `4-State` (`M=4`) Space-Toggled Automata & `Word-Mod4` + First-Ever `PRE-STEP` Closure of All Three State-Machine Families (`N1757`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model, Soundness Upgrade, & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27` (`Space=0`, letters `1..26`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, exhaustive over shared initial state (`q0 in [0..3]` or `wl0 in [0..12]`) at pos `25`, `cap=200k`.
- **Soundness Upgrade for `PRE-STEP` Word-Length-Dependent Space Shuffles (`solve_pre_word_gen`):** Under `PRE-STEP` (permute-then-emit: $P \leftarrow P \circ U_{\text{step}}$ first, then emit $P[p]$), if two aligned panels enter a Space at `d=0` (`H5`), `d=4` (`W1S`), `d=5` (`H1`), or `d=31` (`H6`) with **mismatched** preceding word lengths `wlW != wlE` and distinct Space shuffles $U_{\text{sp}}[wlW] \neq U_{\text{sp}}[wlE]$, the Space shuffles execute *before* emission and both panels reset `wl=0`, keeping the constant bijection exact across all cells with `hMap = (f_post_2) o (f_post_1)^{-1}`. Caught by mandatory `CALIB4` (`wlW=8 != wlE=4` entering `h5[0]=0`) and fixed before the real sweep!
- **Calibrations (4/4 PASS, `status=1`):**
  1. `CALIB1 TOG4_PLAIN` (`M=4`, `R28/35/41/48`, `FARO_OUT`): `status=1`.
  2. `CALIB2 WMOD4_PLAIN` (`wl % 4`, `R28/35/41/48`, `FARO_OUT`): `status=1`.
  3. `CALIB3 PRE_TOG2` (`M=2`, `R28/55`, `FARO_OUT`, `PRE-STEP`): `status=1`.
  4. `CALIB4 PRE_WLEN_POW` ($B^{wl}$, `s=35`, `FARO_OUT`, `PRE-STEP`, mismatched `wlW=8 != wlE=4` entering `h5[0]=0`): `status=1`.

## Results (`277.8s` total)

| Group | Family | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `TOG4_8SCH_CAT43` | `M=4` Space-Toggled (8 schedules $\times$ 28s $\times$ `CAT43`) | 9,632 | 9,632 | **100.00%** | 0 | 0 | 7.4s |
| `TOG4_8SCH_NC237` | `M=4` Space-Toggled (8 schedules $\times$ 10s $\times$ `NC237`) | 18,960 | 18,960 | **100.00%** | 0 | 0 | 3.9s |
| `WMOD4_8SCH_CAT43` | `Word-Mod4` (`wl % 4`, 8 schedules $\times$ 28s $\times$ `CAT43`) | 9,632 | 9,632 | **100.00%** | 0 | 0 | 30.9s |
| `WMOD4_8SCH_NC237` | `Word-Mod4` (`wl % 4`, 8 schedules $\times$ 10s $\times$ `NC237`) | 18,960 | 18,960 | **100.00%** | 0 | 0 | 52.7s |
| `PRE_TOG2_280B_REL_BI` | `PRE-STEP` `M=2` Space-Toggled (`6 rels x 28s` + `(B,B^{-1}) x 10s`, `280 B`) | 49,840 | 49,840 | **100.00%** | 0 | 0 | 40.2s |
| `PRE_TOG3_8SCH_CAT43` | `PRE-STEP` `M=3` Space-Toggled (8 triples $\times$ 28s $\times$ `CAT43`) | 9,632 | 9,632 | **100.00%** | 0 | 0 | 6.9s |
| `PRE_WPAR_6REL_CAT43` | `PRE-STEP` `Word-Parity` (`wl % 2`, 6 rels $\times$ 28s $\times$ `CAT43`) | 7,224 | 7,224 | **100.00%** | 0 | 0 | 21.5s |
| `PRE_WINIT_6REL_CAT43` | `PRE-STEP` `Word-Initial` (`wl == 0`, 6 rels $\times$ 28s $\times$ `CAT43`) | 7,224 | 7,224 | **100.00%** | 0 | 0 | 35.0s |
| `PRE_WLEN_SP_5M_CAT43` | `PRE-STEP` `Word-Len Space` ($R^{\pm wl}\circ B$, $B\circ R^{\pm wl}$, $B^{wl}$, 28s $\times$ `CAT43`) | 6,020 | 6,020 | **100.00%** | 0 | 0 | 18.0s |
| **Grand Total** | | **137,124** | **137,124** | **100.0000%** | **0** | **0** | **277.8s** |

## Scope & Limitations
- Exact exclusion within the stated `K=27`, `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning Cluster-1 model across `M=4` Space-Toggled automata, `wl % 4` word-position schedules, and `PRE-STEP` realizations of all three state-machine families (`Space-Toggled M=2/3`, `Word-Parity`/`Word-Initial`, and `Word-Length-Dependent Space Shuffles`).
- Reopen for `M >= 5`, `K != 27`, `no_adj=False`, `max_wlen > 12`, non-cyclic finite-state transitions, or arbitrary unstructured `B`.
