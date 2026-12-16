# Complete State-Machine, Non-Cyclic `U_0`, & Unified-4-Map `OMIT_PREV_PLAINTEXT` Closure on the `4` Brand-New Non-Affine Deck Families (`221,355/221,416 = 99.9724%` NO, `0` SAT) (`N1767`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27`, `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**. Applied across our `4` brand-new non-affine families (`2D_GRID`, `FEISTEL_XOR_LFSR`, `DLOG_EXP_QR`, `PHYSICAL`: `80` canonical `B`s for Parts 1 & 2b, `20` for Part 2a, ALL `4,978` for Part 3).
- **Calibrations (3/3 PASS, `status=1`):**
  1. `CALIB1 PRE_TOG2 KLONDIKE`: `status=1`.
  2. `CALIB2 TWOGEAR FEIST3`: `status=1`.
  3. `CALIB3 OMIT_U4 s=1 EXP2` (`seed=176701`): `status=1`.

## Results

| Group | Mechanism & Scope | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `TOG2_NEW80_PLAIN` | `M=2` Space-Toggled (`6 rels x 28s` + `(B,B^{-1}) x 10s`, `80 B`, Plain) | 14,240 | 14,240 | **100.00%** | 0 | 0 | 29.0s |
| `TOG2_NEW80_PRE` | `M=2` Space-Toggled (`80 B`, `PRE-STEP`) | 14,240 | 14,240 | **100.00%** | 0 | 0 | 13.4s |
| `TOG3_NEW80_PLAIN` | `M=3` Space-Toggled (`8 triples x 10s`, `80 B`, Plain) | 6,400 | 6,400 | **100.00%** | 0 | 0 | 3.2s |
| `WPAR_NEW80_PLAIN` | `Word-Parity` (`wl % 2`, `6 rels x 10s`, `80 B`, Plain) | 4,800 | 4,800 | **100.00%** | 0 | 0 | 46.9s |
| `WPAR_NEW80_PRE` | `Word-Parity` (`80 B`, `PRE-STEP`) | 4,800 | 4,800 | **100.00%** | 0 | 0 | 13.2s |
| `WINIT_NEW80_PLAIN` | `Word-Initial` (`wl == 0`, `6 rels x 10s`, `80 B`, Plain) | 4,800 | 4,800 | **100.00%** | 0 | 0 | 11.9s |
| `WINIT_NEW80_PRE_2M` | `Word-Initial` (`80 B`, `PRE-STEP`, `200k -> 2M` closing `3` CAPs) | 4,800 | 4,800 | **100.00%** | 0 | 0 | 59.4s |
| `WLEN_SP_NEW80_PLAIN` | `Word-Len Space` ($R^{\pm wl} \circ B, B \circ R^{\pm wl}, B^{wl}$, `80 B`, Plain) | 4,000 | 4,000 | **100.00%** | 0 | 0 | 1.5s |
| `WLEN_SP_NEW80_PRE` | `Word-Len Space` (`80 B`, `PRE-STEP`) | 4,000 | 4,000 | **100.00%** | 0 | 0 | 11.0s |
| `TWOGEAR_1056U_NEW20` | Disjoint Two-Gear non-cyclic `U_0` (`4,060` `U_0` $\times$ `20 B`) | 81,200 | 81,200 | **100.00%** | 0 | 0 | 320.8s |
| `PAR_KCYC_230U_NEW80` | Parallel short-cycle `U_0` (`230` `k=2..41` `U_0` $\times$ `80 B`) | 18,400 | 18,400 | **100.00%** | 0 | 0 | 70.4s |
| `OMIT_U4_NEW4978_12S_2M` | Unified-4-Map `OMIT_PREV` (ALL `4,978` New4 `B`s $\times$ `12` small/zero `s`, `150k -> 2M`) | 59,736 | 59,675 | **99.90%** | 0 | 61 | 713.8s |
| **Grand Total** | | **221,416** | **221,355** | **99.9724%** | **0** | **61** | **1294.5s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion across ALL `161,680` state-machine (Plain + `PRE-STEP`) and non-cyclic `U_0` (`Two-Gear` + `Parallel k-Cycle`) rules on the 4 new non-affine families, plus `99.90%` (`59,675/59,736`, `0` SAT, `61` CAP `UNKNOWN`) under Unified-4-Map `OMIT_PREV_PLAINTEXT` across all `4,978` new non-affine `B`s.
- Reopen for the `61` `OMIT_PREV` CAPs at higher cap, remaining `41` small strides in `[0..26] U [57..82]`, `no_adj=False`, `K != 27`, or arbitrary unstructured `B`.
