# First-Ever Word-Initial & Word-Final Class-Gated Deck Automata (`N1800`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1-class-sound + W1[63:93)`), `K=27` (`Space=0`, `Letters 1..26` split into Class A vs Class B across `4` splits: `V5=AEIOU`, `ALPH=1..13`, `EVEN`, `ETAOI`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, exact `privE` deduplication, `cap=200k`.
- **Calibrations (`4/4` PASS):**
  - `CALIB1 WINIT_CLS_SHUF_PL`: `status=1` (Part 1: `V5`, `wl==0` Vowel -> `MILK_FWD`, `Space=MONGEAN_0`, Plain)
  - `CALIB2 WINIT_STRIDE_PRE`: `status=1` (Part 2A: `V5`, Vowel-init word -> `R^41`, Cons-init -> `R^35`, `PRE-STEP`)
  - `CALIB3 WINIT_SP_MODE_PL`: `status=1` (Part 2B: `ALPH`, `A..M`-init word Space -> `MILK_FWD`, `N..Z` -> `MONGEAN_0`, Plain)
  - `CALIB4 WFINAL_CLS_SP_PL`: `status=1` (Part 3: `V5`, Vowel-ending word Space -> `MILK_FWD`, Cons-ending -> `MONGEAN_0`, Plain)
- **Script:** `scratch/r3_word_initial_and_final_class_automata_2c.py` (`1,397.5s` total wall time).

## Results (ALL `13/13` Slices = `100.0000%` Exact `NO`, `0` SAT, `0` CAP!)

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1A_WINIT_PURE_B300_PL` (`Space=R^s`, `wl==0` Cls A -> `B` × `4` splits × `B300` × `6s`, Plain) | 7,200 | **7,200** | **100.00%** | 0 | 0 | 88.9s |
| `P1A_WINIT_PURE_B300_PRE` (`Space=R^s`, `wl==0` Cls A -> `B` × `4` splits × `B300` × `6s`, `PRE`) | 7,200 | **7,200** | **100.00%** | 0 | 0 | 25.6s |
| `P1B_WINIT_DUAL_NA26SQ_PL` (`Space=B_1`, `wl==0` Cls A -> `B_2` × `26x26 NA26` × `4` splits × `4s`) | 10,816 | **10,816** | **100.00%** | 0 | 0 | 112.2s |
| `P1B_WINIT_DUAL_B300_PL` (`(B,B)/(B,B^-1)` × `B300` × `4` splits × `4s`, Plain) | 9,600 | **9,600** | **100.00%** | 0 | 0 | 96.4s |
| `P1B_WINIT_DUAL_B300_PRE` (`(B,B)/(B,B^-1)` × `B300` × `4` splits × `4s`, `PRE`) | 9,600 | **9,600** | **100.00%** | 0 | 0 | 144.0s |
| `P2A_WINIT_STRIDE_B300_PL` (Word-Init sets word stride `R^{s0}`/`R^{s1}`, `6` pairs × `4` splits × `B300`, Plain) | 7,200 | **7,200** | **100.00%** | 0 | 0 | 70.7s |
| `P2A_WINIT_STRIDE_B300_PRE` (Word-Init sets word stride `R^{s0}`/`R^{s1}`, `6` pairs × `4` splits × `B300`, `PRE`) | 7,200 | **7,200** | **100.00%** | 0 | 0 | 125.1s |
| `P2B_WINIT_SPMODE_NA26SQ` (Word-Init sets word-end Space `B_0`/`B_1`, `26x26 NA26` × `4` splits × `4s`) | 10,816 | **10,816** | **100.00%** | 0 | 0 | 113.0s |
| `P2B_WINIT_SPMODE_B300_PL` (Word-Init sets Space `B`/`B^-1`/`R^41 o B` × `B300` × `4` splits × `4s`, Plain) | 9,600 | **9,600** | **100.00%** | 0 | 0 | 118.7s |
| `P2B_WINIT_SPMODE_B300_PRE` (Word-Init sets Space `B`/`B^-1`/`R^41 o B` × `B300` × `4` splits × `4s`, `PRE`) | 9,600 | **9,600** | **100.00%** | 0 | 0 | 121.1s |
| `P3A_WFINAL_SP_NA26SQ_PL` (Word-Final letter class selects Space `B_0`/`B_1`, `26x26 NA26` × `4` splits × `4s`) | 10,816 | **10,816** | **100.00%** | 0 | 0 | 118.0s |
| `P3B_WFINAL_SP_B300_PL` (Word-Final class selects Space `B`/`B^-1`/`R^41oB`/`R^s` × `B300` × `4` splits × `4s`, Plain) | 14,400 | **14,400** | **100.00%** | 0 | 0 | 83.7s |
| `P3B_WFINAL_SP_B300_PRE` (Word-Final class selects Space `B`/`B^-1`/`R^41oB`/`R^s` × `B300` × `4` splits × `4s`, `PRE`) | 14,400 | **14,400** | **100.00%** | 0 | 0 | 78.1s |
| **Grand Total** | **128,448** | **128,448** | **100.0000%** | **0** | **0** | **1,397.5s** |

## Conclusions (Model-Conditional)
All `128,448` tested rules across all three 0%-prior-coverage Word-Boundary Class-Gated Deck Automaton architectures (Word-Initial Class-Gated Shuffle `44,416`, Word-Initial Class-Set Word-State Stride/Space Automaton `44,416`, and Word-Final Class-Gated Space Shuffle `39,616`) across `V5`, `ALPH`, `EVEN`, `ETAOI`, `B300`, `NA26xNA26`, Plain & `PRE-STEP`, are exact `NO` (`0` SAT, `0` CAP) within the stated `K=27`, `no_adj=True`, `max_wlen=12` Cluster-1 scope.
