# Broad Syllable-Boundary & Class-Transition Bigram-State Machines Across `B300`, `NA26xNA26`, & `PRE-STEP` (`N1794`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1-CV-sound + W1[63:93)`), `K=27` (`Space=0`, `Letters=1..26`), bracketed `E1/W1` spaces `d=0,3,8`, `vr<=3`, `cr<=5`, `max_wlen=12`, E1-class-sound (differing `E1` letters narrowed only to all `26` letters `1..26`), zero-overflow exact `privE` deduplication (`MAX_AE=7000`), `cap=300k`.
- **Four Bigram-Transition Trigger Modes (`prev_cls -> cur_cls`, Space resets `prev_cls=SP`):**
  - Mode 0 (`V -> C` Syllable Coda), Mode 1 (`C -> V` Syllable Onset), Mode 2 (`V <-> C` Any Class Flip), Mode 3 (`SAME` Class `C->C/V->V`).
- **Calibrations (`4/4` PASS):**
  - `CALIB V5_CODA_PURE_PL`: `status=1`
  - `CALIB V5_ONSET_DUAL_PR`: `status=1`
  - `CALIB V5_FLIP_DUAL_PL`: `status=1`
  - `CALIB V6Y_SAME_PURE_PL`: `status=1`
- **Script:** `scratch/r3_broad_syllable_cv_transition_and_classflip_b300.py` (`2,536.5s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1_PURE_TRANS_B300_PL` (`V5`, 4 modes × `B300` × `6s`, Plain) | 7,200 | **3,806** | **52.86%** | 0 | 3,394 | 314.8s |
| `P1_PURE_TRANS_B300_PRE` (`V5`, 4 modes × `B300` × `6s`, `PRE`) | 7,200 | **908** | **12.61%** | 0 | 6,292 | 235.8s |
| `P2_DUAL_TRANS_B300_PL` (`V5`, 4 modes × `B300` × `{(B,B),(B,B^-1)}` × `4s`, Plain) | 9,600 | **2,064** | **21.50%** | 0 | 7,536 | 449.0s |
| `P2_DUAL_TRANS_B300_PRE` (`V5`, 4 modes × `B300` × `{(B,B),(B,B^-1)}` × `4s`, `PRE`) | 9,600 | **799** | **8.32%** | 0 | 8,801 | 448.4s |
| `P3_DUAL_TRANS_NA26SQ_PL` (`V5`, modes 0–2 × `26x26 NA26` × `4s`, Plain) | 8,112 | **671** | **8.27%** | 0 | 7,441 | 408.7s |
| `P4_ALT_V6Y_B300_PL` (`V6_Y AEIOUY`, modes 0–2 × Pure+Dual × `B300` × `4s`, Plain) | 7,200 | **2,991** | **41.54%** | 0 | 4,209 | 307.7s |
| `P4_ALT_ETAOI_B300_PL` (`ETAOI`, modes 0–2 × Pure+Dual × `B300` × `4s`, Plain) | 7,200 | **3,453** | **47.96%** | 0 | 3,747 | 292.9s |
| **Grand Total** | **56,112** | **14,692** | **26.1833%** | **0** | **41,420** | **2,536.5s** |

## Conclusions (Model-Conditional)
`14,692 / 56,112` (`26.18%`) rules across all 4 bigram-transition modes (`V->C`, `C->V`, `V<->C`, `SAME`) on `B300` (`NA26 + NC194 + NEW80`), `NA26xNA26`, Plain & `PRE-STEP`, and `V5 / V6_Y / ETAOI` are exact `NO` with **`0` SAT**; the `41,420` `CAP` entries are `UNKNOWN` (not exclusions; driven by high-frequency `V<->C` / `SAME` and dual non-commuting shuffles expanding `privE` at `cap=300k`).
