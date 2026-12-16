# Four 0%-Tested Within-Word Moving Read-Head & Capitalization-Bank 2-Class Machines (`N1791`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27` (`Space=0`, `Letters=1..26`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, `cap=200k`. At word-position `wl` (`0`-indexed from start of word; Space resets `wl=0`), letter `p in 1..26` reads from slot `(off[wl] + p) mod 83`.
- **Calibrations (`4/4` PASS):**
  - `CALIB1 CAP_BANK_PL`: `status=1` (`off_init=41`, `s=35`, `MONGEAN_0`, Plain)
  - `CALIB2 SMALL_S1_READHD`: `status=1` (small deck stride `s=1`, read-head step `d=34`, `MONGEAN_0`, Plain)
  - `CALIB3 STATIC_WLEN_SP`: `status=1` (static deck `s=0` between spaces, `d=35`, Space `MONGEAN_0 o R^{wl}`, Plain)
  - `CALIB4 STATIC_TOG2_HD`: `status=1` (static deck `s=0`, `d=35`, `M=2` Space-Toggled `{MONGEAN_0, MILK_FWD}`, Plain)
- **Script:** `scratch/r3_within_word_moving_bank_and_cap_bank_2c.py` (`263.0s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1A_CAPBANK_82_NA26_PL` (`all 82 off_init` × `NA26` × `8s`, Plain) | 17,056 | **17,056** | **100.00%** | 0 | 0 | 38.8s |
| `P1A_CAPBANK_82_NA26_PRE` (`all 82 off_init` × `NA26` × `8s`, `PRE`) | 17,056 | **17,056** | **100.00%** | 0 | 0 | 6.0s |
| `P1B_CAPBANK_10_B300_PL` (`10 off_init` × `B300` × `6s`, Plain) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 5.2s |
| `P1B_CAPBANK_10_B300_PRE` (`10 off_init` × `B300` × `6s`, `PRE`) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 10.9s |
| `P2A_SMALLS_READHD_B300_PL` (`20 (s,d)` incl. `s=1..13` × `B300`, Plain) | 6,000 | **6,000** | **100.00%** | 0 | 0 | 14.0s |
| `P2A_SMALLS_READHD_B300_PRE` (`20 (s,d)` incl. `s=1..13` × `B300`, `PRE`) | 6,000 | **6,000** | **100.00%** | 0 | 0 | 10.9s |
| `P2B_STATIC_WLENSP_B300_PL` (`s=0`, `8 c` × `8 d` × `B300`, Plain) | 19,200 | **19,200** | **100.00%** | 0 | 0 | 4.9s |
| `P2C_STATIC_TOG2_HD_PL` (`s=0`, `200 NA26 pairs x 15d + B300 x 2 x 10d`) | 9,000 | **9,000** | **100.00%** | 0 | 0 | 52.1s |
| `P3A_ALT_BANK_MOD2_B300_PL` (`wl%2` × `20 offsets` × `B300` × `6s`, Plain) | 36,000 | **36,000** | **100.00%** | 0 | 0 | 19.5s |
| `P3B_ALT_BANK_MOD3_B300_PL` (`wl%3` × `10 progs` × `B300` × `6s`, Plain) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 14.6s |
| **Grand Total** | **164,312** | **164,312** | **100.0000%** | **0** | **0** | **263.0s** |

## Conclusions (Model-Conditional)
All `164,312` tested rules across Word-Initial Capitalization Readout Banks (`70,112`), Within-Word Moving Read-Head with Small Deck Strides `s=1..13` (`12,000`), Static-Deck `s=0` + Word-Length-Cut Space (`19,200`), Static-Deck `s=0` + `M=2` Space-Toggled `{B_0, B_1}` (`9,000`), and Within-Word Alternating Readout Banks `wl%2`/`wl%3` (`54,000`) are exact `NO` (`0` SAT, `0` CAP) within the stated `K=27`, `no_adj=True`, `max_wlen=12` Cluster-1 scope.
