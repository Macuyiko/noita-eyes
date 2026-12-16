# Wave 4 E1-Anagram-Sound 3-Class Reopening: OMIT_PREV_PLAINTEXT, Strided M2/M3, Non-Cyclic `FIX_SP0`/`FIX_LAST`, Always-Rotate+Space-B, and 483 D3/D9 Elementary Moves (`N1601`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Wave 4 of the critical E1-anagram-sound reopening of commuting 3-Class XGAK (fixing the `E1/W1` anagrammed `(C, V)` blind spot in `N1516–N1591` via Exact Prime-83 Multiset-Anagram Union at `privW` and `d=4..7`), exact arbitrary-`P_0 in S_83` Cluster-1 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`):
  1. **OMIT_PREV_PLAINTEXT Shift-Down (`5` partitions: `VFIRST/VLAST/ALPH/FIRST8/LAST8`, `TOP8 x 6 rels x 28` strides)**: `6,720` rules (`cap=400k`).
  2. **Strided `M2` (`slot(p)=2*p mod 83`) & `M3` (`slot(p)=3*p mod 83`)** (where `s=+-1` is strictly zero-repeat; `V5/ALPH/EVEN/ETAO x TOP8 x 6 rels`, `cap=400k`): `4,032` rules.
  3. **Non-Cyclic Commuting 3-Class (`FIX_SP0` on `V5/ALPH`, `FIX_LAST` on `V5`, `TOP8 x 6 rels x 28s`, `cap=400k`)**: `4,032` rules.
  4. **Always-Rotate + Space-B (`U_sp = R^{s0} o B` & `B o R^{s0}`, `TOP8 x 6 rels x 28s` across `V5/ALPH/EVEN/ETAO`, `cap=400k`)**: `10,752` rules.
  5. **All `483` Canonical RS02 D3/D9 Elementary Moves (`swaps`, `rev_slices`, `slides`) in `VOWELS_5` (`6 rels x 10 core s`, `cap=300k`)**: `28,980` rules.

## Mandatory Planted Calibrations (`3/3` PASS)
1. `CALIB1 OMITPT VFIRST ANAG`: `status=1` (recovers planted `'a'`-after-Space shift-down + anagrammed `E1/W1` on `FARO_OUT`, arbitrary `P_0`).
2. `CALIB2 DUAL M2 (1,82) ANAG`: **`old_strict=0, new_anag_union=1`** (confirms old solver blind spot on anagrammed strided `M2` `s=(+1, -1)` and exact recovery by new anagram-union solver).
3. `CALIB3 FIX_SP0 3C ANAG`: `status=1` (recovers planted non-83-cycle `FIX_SP0` commuting 3-Class with anagrammed `E1/W1`).

## Results (`1427.3s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ANAG_3C_OMITPT_5P` | `6,720` | `6,116` | `91.01%` | `0` | `604` | `281.2s` |
| `ANAG_3C_M2_4P` | `2,304` | `2,120` | `92.01%` | `0` | `184` | `105.5s` |
| `ANAG_3C_M3_4P` | `1,728` | `1,610` | `93.17%` | `0` | `118` | `74.1s` |
| `ANAG_3C_FIXSP0_V5` | `1,344` | `1,342` | `99.85%` | `0` | `2` | `46.4s` |
| `ANAG_3C_FIXSP0_ALPH` | `1,344` | `1,315` | `97.84%` | `0` | `29` | `51.7s` |
| `ANAG_3C_FIXLST_V5` | `1,344` | `1,313` | `97.69%` | `0` | `31` | `64.7s` |
| `ANAG_ALWROT_V5_T8` | `2,688` | `2,682` | `99.78%` | `0` | `6` | `93.2s` |
| `ANAG_ALWROT_ALPH_T8` | `2,688` | `2,520` | `93.75%` | `0` | `168` | `108.2s` |
| `ANAG_ALWROT_EVEN_T8` | `2,688` | `2,616` | `97.32%` | `0` | `72` | `113.5s` |
| `ANAG_ALWROT_ETAO_T8` | `2,688` | `2,515` | `93.56%` | `0` | `173` | `128.6s` |
| `ANAG_3C_ELEM483_V5` | `28,980` | `28,942` | `99.87%` | `0` | `38` | `274.2s` |
| **Grand Total** | **`54,516`** | **`53,091`** | **`97.3861%`** | **`0`** | **`1,425`** | **`1427.3s`** |

## Scope & Revisit Conditions
- `1,425` capped rules remain strictly `UNKNOWN` (not excluded).
- Unbracketed `d=0,3,8`, higher caps on capped rules, non-`TOP8` `B` (for subfamilies 1–4), non-`V5` `ELEM483`, uncoupled `(s0,s1)`, and arbitrary unstructured `B in S_83` are outside this scope.
