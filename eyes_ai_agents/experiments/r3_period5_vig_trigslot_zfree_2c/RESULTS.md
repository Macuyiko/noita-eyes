# First-Ever Period-5 Vigenere-Keyed Trigger-Slot 2-Class Deck Ciphers (`no_adj=True` & `ZFREE`) (`N1796`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27`, **ZERO `d=0,3,8` pinning**, `cap=200k`. At step `t`, slot `j_sp[t % 5]` triggers Space-shuffle `B`, while the remaining `26` slots of `[0..26] \ {j_sp[t % 5]}` (or `[1..26]` when `j_sp[t % 5] >= 27`) step by `R^s`. In `ZFREE` mode (`no_adj=False`, `max_wlen=99`, `max_adj_trig=3`), this exactly models a Period-5 Vigenere-shifted trigger (`p_t == key[t % 5] mod 27 -> B`) allowing adjacent triggers and unbounded non-trigger runs.
- **Calibrations (`3/3` PASS):**
  - `CALIB1 NOITA_TRIG_PL`: `status=1` (`no_adj=True`, `NOITA=(14,15,9,20,1)`, Plain)
  - `CALIB2 MAGIC_TRIG_PRE`: `status=1` (`no_adj=True`, `MAGIC=(13,1,7,9,3)`, `PRE-STEP`)
  - `CALIB3 ZFREE_VIG_DUAL`: **`strict=0, zfree=1`** (planted adjacent triggers + 14-char non-trigger run)
- **Script:** `scratch/r3_period5_vig_trigslot_zfree_and_multitrig_2c.py` (`201.9s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1_KW20_B300_PL` (`20` 5-let keywords × `B300` × `6s`, Plain) | 36,000 | **36,000** | **100.00%** | 0 | 0 | 39.2s |
| `P1_KW20_B300_PRE` (`20` 5-let keywords × `B300` × `6s`, `PRE`) | 36,000 | **36,000** | **100.00%** | 0 | 0 | 18.7s |
| `P2A_RAND27_200_NA26_PL` (`200` random `[0..26]^5` × `NA26` × `6s`, Plain) | 31,200 | **31,200** | **100.00%** | 0 | 0 | 12.6s |
| `P2B_RAND83_200_NA26_PL` (`200` scattered `[0..82]^5` × `NA26` × `6s`, Plain) | 31,200 | **31,200** | **100.00%** | 0 | 0 | 13.2s |
| `P3_ZFREE_KW20_B300_PL` (`ZFREE`, `20` keywords × `B300` × `4s`, Plain) | 24,000 | **24,000** | **100.00%** | 0 | 0 | 41.6s |
| `P3_ZFREE_KW20_B300_PRE` (`ZFREE`, `20` keywords × `B300` × `4s`, `PRE`) | 24,000 | **24,000** | **100.00%** | 0 | 0 | 40.4s |
| **Grand Total** | **182,400** | **182,400** | **100.0000%** | **0** | **0** | **201.9s** |

## Conclusions (Model-Conditional)
All `182,400` tested Period-5 Vigenere-Keyed Trigger-Slot rules — across `20` Noita/structured 5-letter keywords (`NOITA, MAGIC, EYES_, TRUTH, WORLD, LIGHT, CHAOS, MINA_, RUNES, ALCHY, SHIFT, CIPHR`, etc.), `400` random/scattered 5-slot patterns, both Plain & `PRE-STEP`, and both `no_adj=True` (`134,400`) & format-free `ZFREE` (`48,000`) — are exact `NO` (`0` SAT, `0` CAP) within the stated `K=27` Cluster-1 scope.
