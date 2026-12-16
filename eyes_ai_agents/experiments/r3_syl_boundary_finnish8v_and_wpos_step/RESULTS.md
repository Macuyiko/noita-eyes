# N1564: Finnish 8-Vowel/9-Vowel `3-Class` XGAK (`K=29/30`, Plain & `PRE-STEP`) & Alternating Word-Position Letter Step (`wl % 2`, `wl % 3`)

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 — Finnish `8`-Vowel (`{a,e,i,o,u,y,ä,ö}`) & `9`-Vowel (`+å`) `3-Class` XGAK (`K=29` & `K=30`, bracketed `d=0,3,8`, `r0<=5, r1<=4`, `cap=500,000`):** Finnish has 8 vowels (~48% of text; `'y'` is always a vowel), which English `V5={a,e,i,o,u}` sweeps missed! Swept `FIN8V_K29_TOP8_28S` (`1,344`), `FIN8V_K29_REM35` (`2,100`), `FIN9V_K30_TOP8_26S` (`1,248`), and `FIN8V_K29_PRESTEP` (`1,344`).
  2. **Part 2 — Alternating Word-Position Letter Step (`wl % 2` & `wl % 3`, `cap=200,000`):** Space applies `B` & resets `wl=0`; letter at position `wl` in word applies `R^{s_{wl % M}}` (`M=2` or `3`, exhaustive over initial `wl_25 % M`). Swept `CAT43 x 6 rels x 32s` (`8,256`), `NONCAT237 x 3 rels x 32s` (`22,752`), and `MOD3 CAT43 x 4 triples x 32s` (`5,504`).
- **Script:** `r3_syl_boundary_finnish8v_and_wpos_step.py` (24-thread Numba). Note: a syllable-boundary (`V->C` / `C->V`) B-trigger sub-model was dropped at pre-sweep calibration because `V->C` occurs frequently inside `privE`, causing `n_ae ~ 4,000` and capping calibration at `500k`.

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB1 FINNISH_8V K=29 M0`: `status=1`
- `CALIB2 FINNISH_8V PRE FO`: `status=1`
- `CALIB3 WPOS_MOD2 M0 27/54`: `status=1`
- `CALIB4 WPOS_MOD3 FO 27/54`: `status=1`

## Results (`42,548` rules, `490.0s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `FIN8V_K29_TOP8_28S` (`cap=500k`) | 1,344 | 1,330 | 98.96% | 0 | 14 | 34.9s |
| `FIN8V_K29_REM35` (`cap=500k`) | 2,100 | 2,035 | 96.90% | 0 | 65 | 54.5s |
| `FIN9V_K30_TOP8_26S` (`cap=500k`) | 1,248 | 1,174 | 94.07% | 0 | 74 | 74.9s |
| `FIN8V_K29_PRESTEP` (`cap=500k`) | 1,344 | 1,318 | 98.07% | 0 | 26 | 48.5s |
| `WPOS_MOD2_CAT43` (`cap=200k`) | 8,256 | 8,256 | 100.00% | 0 | 0 | 37.5s |
| `WPOS_MOD2_NC237` (`cap=200k`) | 22,752 | 22,752 | 100.00% | 0 | 0 | 142.7s |
| `WPOS_MOD3_CAT43` (`cap=200k`) | 5,504 | 5,504 | 100.00% | 0 | 0 | 38.3s |
| **TOTAL** | **42,548** | **42,369** | **99.5793%** | **0** | **179** | **490.0s** |

## Scope & Interpretation
- **Observed:** `42,369/42,548` (`99.5793%`) exact `NO`, `0` `SAT`, `179` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.00%` of all `36,512` alternating word-position `wl % 2` & `wl % 3` letter-step rules across `CAT43` & `NONCAT237`, plus `5,857/6,036` (`97.03%`) of Finnish 8-vowel/9-vowel `3-Class` XGAK (`K=29/30`, Plain & `PRE-STEP`).
- **Revisit conditions:** Higher caps on the `179` Finnish 8/9-vowel `3-Class` `CAP`s, unbracketed Finnish `3-Class`, or syllable-boundary `B`-triggers with tighter `privE` pruning.
