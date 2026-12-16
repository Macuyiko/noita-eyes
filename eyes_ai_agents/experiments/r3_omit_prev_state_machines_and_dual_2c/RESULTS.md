# `N1802` — Shift-Down `OMIT_PREV_PLAINTEXT` Across All Major 2-Class State Machines & Dual-Shuffle Families (Small/Zero Strides $s \in \{0, 1, 2, 5, 13, 27, 35, 41, 82\}$)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6` + `E1` + `W1[63:93)`), `K=27` Shift-Down `OMIT_PREV_PLAINTEXT` ($p_t \ne p_{t-1}$; slot $q_t = p_t$ if $p_t < p_{t-1}$ else $p_t - 1$, so Space $p_t=0$ ALWAYS reads slot `0` and letters $p_t \in [1..26]$ ALWAYS read in `[0..25]`), `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning, cap=`200,000` nodes/rule.
- **Why this matters:** Standard $K=27$ reading requires $s \ge 27$ (or $s \le 56$) to avoid lag-1 symbol repeats; `OMIT_PREV_PLAINTEXT` unlocks small and zero deck strides $s \in \{0, 1, 2, 5, 13, 27, 35, 41, 82\}$ across four 0%-tested 2-Class state-machine families over `B300` (`NA26` + `NC194` + `NEW80`) & `NA26 x NA26`.
- **Falsifier:** Any `SAT` (`status=1`) rule is printed immediately and independently audited.

## Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
1. `CALIB1 OMIT_TOG2_S1` ($M=2$ Space-Toggle $\{s=1, 2\}$, `MONGEAN_0`): `status=1` (PASS)
2. `CALIB2 OMIT_P5_SP_S1` (Period-5 `NOITA` cut-shifted Space, $s=1$): `status=1` (PASS)
3. `CALIB3 OMIT_WLEN_S0` (Word-Length-Cut Space $B \circ R^{wl}$, $s=0$): `status=1` (PASS)
4. `CALIB4 OMIT_WINIT_S1` (Word-Initial Dual-Shuffle Space=`MONGEAN_0`, `wl==0`=`MILK_FWD`, $s=1$): `status=1` (PASS)

## Exact Results (`367.1s` total)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_OMIT_TOG2..4_B300` | $M \in \{2,3,4\}$ Space-Toggled Letter-Stride (`20` schedules incl. `s=0,1,2,5,13`) & Space-Shuffle (`{B, B^-1}`, `B o R^q` $\times$ `8` strides) $\times$ `B300` | 20,400 | 20,366 | 99.83% | 0 | 34 | 65.0s |
| `P2A_OMIT_P5_SPACE_B300` | Period-5 Space Shuffles (`6` cut patterns incl. `NOITA`, `MAGIC`) $\times$ `B300` $\times$ `9` strides (`0,1,2,5,13,27,35,41,82`) | 16,200 | 16,175 | 99.85% | 0 | 25 | 48.1s |
| `P2B_OMIT_EVERY5_B300` | Every-5th-Position Shuffle (`r=0..4`, Pure & Dual + Space) $\times$ `B300` $\times$ `9` strides | 27,000 | 26,916 | 99.69% | 0 | 84 | 63.0s |
| `P3_OMIT_WLEN_SP_B300` | Word-Length-Cut Space $B \circ R^{c \cdot wl}$ ($c \in \{1,2,3,5,13,41\}$) $\times$ `B300` $\times$ `9` strides | 16,200 | 16,200 | **100.00%** | 0 | **0** | 35.0s |
| `P4_OMIT_WINIT_DUAL_ALL` | Word-Initial Dual-Shuffle (`Space=B_1`, `wl==0 -> B_2`: all `NA26xNA26` + `B300` `{B, B^-1, R^41 B}`) $\times$ `9` strides | 14,184 | 14,162 | 99.84% | 0 | 22 | 79.5s |
| **Grand Total** | **All 5 Shift-Down `OMIT_PREV_PLAINTEXT` State-Machine Slices** | **93,984** | **93,819** | **99.8244%** | **0** | **165** | **367.1s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** `93,819` exact `NO` rules across the 5 Shift-Down `OMIT_PREV_PLAINTEXT` state-machine slices above (`0` `SAT`).
- **UNKNOWN (not excluded):** `165` rules that reached the `200,000`-node cap (`34` in `P1`, `25` in `P2A`, `84` in `P2B`, `0` in `P3`, `22` in `P4`).
- **Revisit:** Reopen the `165` `CAP` rules at higher node cap (`2M+`), or test ciphertext-omission (`OMIT_PREV_CIPHERTEXT`), `PRE-STEP`, `no_adj=False`, `K != 27`, or non-catalog arbitrary $B \in S_{83}$.
