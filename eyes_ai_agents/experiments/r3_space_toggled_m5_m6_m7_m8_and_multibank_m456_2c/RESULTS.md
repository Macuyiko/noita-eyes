# First-Ever `M=5, 6, 7, 8` Space-Toggled Finite-State Deck Automata & `M=4, 5, 6` Multi-Bank Readout Windows (`N1797`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27` (`Space=0`, `Letters=1..26`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, `cap=200k`. State `q in {0..M-1}` advances `q <- (q + 1) % M` on every Space (note `M=5, 6` match the natural 5–6 English words per 30-char `W1S` window!).
- **Calibrations (`4/4` PASS):**
  - `CALIB TOG5_STRIDE_PL`: `status=1` (`M=5` word-toggled letter strides, Plain)
  - `CALIB TOG6_SPACE_PRE`: `status=1` (`M=6` word-toggled cut-shifted Space, `PRE-STEP`)
  - `CALIB TOG5_MBANK_PL`: `status=1` (`M=5` word-toggled multi-bank readout, Plain)
  - `CALIB TOG8_STRIDE_PL`: `status=1` (`M=8` word-toggled letter strides, Plain)
- **Script:** `scratch/r3_space_toggled_m5_m6_m7_m8_and_multibank_m456_2c.py` (`87.8s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1_TOG5..8_STRIDE_B300_PL` (`M=5..8` × `10` stride scheds × `B300`, Plain) | 12,000 | **12,000** | **100.00%** | 0 | 0 | 26.9s |
| `P1_TOG5..8_STRIDE_B300_PRE` (`M=5..8` × `10` stride scheds × `B300`, `PRE`) | 12,000 | **12,000** | **100.00%** | 0 | 0 | 1.9s |
| `P2A_TOG5..8_SPCUT_B300_PL` (`M=5..8` × `6` cut pats × `B300` × `4s`, Plain) | 28,800 | **28,800** | **100.00%** | 0 | 0 | 5.1s |
| `P2A_TOG5..8_SPCUT_B300_PRE` (`M=5..8` × `6` cut pats × `B300` × `4s`, `PRE`) | 28,800 | **28,800** | **100.00%** | 0 | 0 | 5.8s |
| `P2B_TOG5..8_BINV_DIST_PL` (`M=5..8` `{B,B^-1}` `B300` + `200` `M`-dist `NA26` × `4s`) | 12,800 | **12,800** | **100.00%** | 0 | 0 | 2.0s |
| `P3_TOG4..6_MBANK_B300_PL` (`M=4,5,6` × `12` bank scheds × `B300` × `4s`, Plain) | 43,200 | **43,200** | **100.00%** | 0 | 0 | 10.9s |
| `P3_TOG4..6_MBANK_B300_PRE` (`M=4,5,6` × `12` bank scheds × `B300` × `4s`, `PRE`) | 43,200 | **43,200** | **100.00%** | 0 | 0 | 10.0s |
| **Grand Total** | **180,800** | **180,800** | **100.0000%** | **0** | **0** | **87.8s** |

## Conclusions (Model-Conditional)
All `180,800` tested rules across `M=5, 6, 7, 8` Space-Toggled Letter-Stride Automata (`24,000`), `M=5, 6, 7, 8` Space-Toggled Space-Shuffle Automata (`70,400`), and `M=4, 5, 6` Space-Toggled Multi-Bank Readout Windows (`86,400`) are exact `NO` (`0` SAT, `0` CAP) in `87.8s` within the stated `K=27`, `no_adj=True`, `max_wlen=12` Cluster-1 scope.
