# N1598 — Wave 2 E1-Anagram-Sound `3-Class` Reopening (`NONCAT237`, `PRNG157`, `898` Exact `RS02 poro/gummikana` Human-Seed `B`s) & First-Ever Triple-Hardened Zero-Bracketing + E1-Anagram-Sound `3-Class` (`664/672 = 98.81%`; Total `151,010/172,752 = 87.4143%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7`, `no_adj=True`, `max_wlen=12`.
  - **Parts 1–3:** Bracketed `d=0,3,8`, `6 rels x 10 core s` (`cap=400k` on `NONCAT237`/`PRNG157`, `cap=300k` on `898` `PORO_HUMAN` `B`s).
  - **Part 4 (`ANAG_UNBRACK_V5_T4_12M`):** **TRIPLE-HARDENED** (**ZERO `d=0,3,8` space pinning** AND **100% E1-anagram-sound**), `TOP4 B x 6 rels x 28s = 672` rules at `cap=12,000,000`.
- **Mandatory Triple-Hardened Dual Calibration:** Planted **letters at `d=0, 3, 8`** AND **anagrammed `CVVC` vs `CVCV` in `privW` + `VVCC` vs `CVVC` in `d=4..7`** (`FARO_OUT`, `(35, 70)`):
  - `TRIPLE DUAL CALIB UNBRACK+ANAG`: `old_unbrack = 0`, `new_anag_unbrack = 1` (**PASS**).

## Results (`7193.1s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `ANAG_NC237_V5` | `237` Non-Catalog `B`, `VOWELS_5` | `14,220` | `13,954` | `98.13%` | `0` | `266` | `365.7s` |
| `ANAG_NC237_ALPH` | `237` Non-Catalog `B`, `ALPH_HALVES` | `14,220` | `11,962` | `84.12%` | `0` | `2,258` | `721.4s` |
| `ANAG_NC237_EVEN` | `237` Non-Catalog `B`, `EVEN_ODD` | `14,220` | `12,035` | `84.63%` | `0` | `2,185` | `510.5s` |
| `ANAG_NC237_ETAO` | `237` Non-Catalog `B`, `ETAOIN6` | `14,220` | `12,383` | `87.08%` | `0` | `1,837` | `398.3s` |
| `ANAG_NC237_PRE_V5` | `237` Non-Catalog `B`, `PRE-STEP VOWELS_5` | `14,220` | `14,074` | `98.97%` | `0` | `146` | `400.5s` |
| `ANAG_PRNG157_V5` | `157` LuaJIT2.1+9 engine `B`, `VOWELS_5` | `9,420` | `9,157` | `97.21%` | `0` | `263` | `299.0s` |
| `ANAG_PRNG157_ALPH` | `157` LuaJIT2.1+9 engine `B`, `ALPH_HALVES` | `9,420` | `7,093` | `75.30%` | `0` | `2,327` | `481.5s` |
| `ANAG_PRNG157_EVEN` | `157` LuaJIT2.1+9 engine `B`, `EVEN_ODD` | `9,420` | `7,142` | `75.82%` | `0` | `2,278` | `503.8s` |
| `ANAG_PRNG157_ETAO` | `157` LuaJIT2.1+9 engine `B`, `ETAOIN6` | `9,420` | `7,698` | `81.72%` | `0` | `1,722` | `473.3s` |
| `ANAG_PRNG157_PRE_V5` | `157` LuaJIT2.1+9 engine `B`, `PRE-STEP VOWELS_5` | `9,420` | `9,311` | `98.84%` | `0` | `109` | `406.0s` |
| `ANAG_PORO_V5` | `898` exact `RS02 poro/gummikana` human-seed `B`, `V5` | `53,880` | `45,537` | `84.52%` | `0` | `8,343` | `1837.3s` |
| `ANAG_UNBRACK_V5_T4_12M` | **ZERO `d=0,3,8` + E1-Anagram-Sound** `TOP4 V5` (`cap=12M`) | `672` | `664` | `98.81%` | `0` | `8` | `734.9s` |
| **Total** | | **`172,752`** | **`151,010`** | **`87.4143%`** | **`0`** | **`21,742`** | **`7193.1s`** |

## Scope Boundary
Reopens and proves exact `NO` (`0` SAT) across `151,010/172,752` (`87.41%`) E1-anagram-sound `NONCAT237`/`PRNG157`/`PORO_HUMAN` rules plus `98.81%` (`664/672`, `8` CAP) of first-ever triple-hardened (`ZERO d=0,3,8` + E1-anagram-sound) `TOP4 V5`. `21,742` `CAP` rules remain `UNKNOWN`; higher caps, unbracketed non-`TOP4` `B`, `max_adj_sp>=2`, and arbitrary unstructured `B` remain outside scope.
