# Triple-Hardened (`ZERO d=0,3,8` + E1-Anagram-Sound, `12M`) `FLAGSHIP16`/`SP26`/`ASCII-32`/`FIN8V` & `100.0000%` `3M`-Cap `CAT43`/`TOP8` E1-Anagram-Sound `3-Class` Closure (`N1743`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Exact arbitrary-`P_0 in S_83` Cluster-1 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7`, `no_adj=True`, `max_wlen=12`, `6 rels x 28s` / `26s` for `K=29`):
  1. **Part 1 — Triple-Hardened (`ZERO d=0,3,8` Space Pinning + E1-Anagram-Sound, `cap=12M`):**
     - `ANAG_UNBR_V5_REM12_12M`: Remaining `12` `FLAGSHIP16` `B`s (`2,016` rules; combined with `N1598` `TOP4`, completes ALL `16/16 FLAGSHIP16 B`s at `2,612 / 2,688 = 97.17%` exact `NO`!).
     - First-ever triple-hardened `ANAG_UNBR_SP26_T4_12M` (`672`), `ANAG_UNBR_ASC32_T4_12M` (`672`), & `ANAG_UNBR_FIN8V_T4_12M` (`624`).
  2. **Part 2 — High-Cap (`cap=3M`, `7.5x` `N1596`) Closure of ALL `CAT43` & `TOP8` E1-Anagram-Sound `3-Class` Groups (`bracketed d=0,3,8`):**
     - `ANAG_V5_CAT43_3M`, `ANAG_SP26_CAT43_3M`, `ANAG_ASC32_CAT43_3M`, `ANAG_PRE_V5_CAT43_3M` (`43/43` catalog `B`s = `7,224` each!) + `ANAG_ALPH_T8_3M`, `ANAG_EVEN_T8_3M`, `ANAG_ETAO_T8_3M`, `ANAG_FIN8V_T8_3M` (`TOP8` = `5,280`) = **`34,176` rules**.

## Mandatory Triple Dual Planted Calibrations (`2/2` PASS)
1. `CALIB1 TRIPLE SP26 V5`: **`old_unbrack=0, new_anag_unbrack=1`** (letters at `d=0,3,8` + anagrammed `E1/W1` on `FARO_OUT`, arbitrary `P_0`).
2. `CALIB2 TRIPLE ASC32 V5`: **`old_unbrack=0, new_anag_unbrack=1`** (letters at `d=0,3,8` + anagrammed `E1/W1` on `REV`, arbitrary `P_0`).

## Results (`5411.6s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ANAG_UNBR_V5_REM12_12M` | `2,016` | `1,948` | `96.63%` | `0` | `68` | `1571.8s` |
| `ANAG_UNBR_SP26_T4_12M` | `672` | `665` | `98.96%` | `0` | `7` | `746.5s` |
| `ANAG_UNBR_ASC32_T4_12M` | `672` | `666` | `99.11%` | `0` | `6` | `742.5s` |
| `ANAG_UNBR_FIN8V_T4_12M` | `624` | `391` | `62.66%` | `0` | `233` | `775.8s` |
| `ANAG_V5_CAT43_3M` | `7,224` | `7,224` | `100.00%` | `0` | `0` | `374.2s` |
| `ANAG_SP26_CAT43_3M` | `7,224` | `7,224` | `100.00%` | `0` | `0` | `254.9s` |
| `ANAG_ASC32_CAT43_3M` | `7,224` | `7,224` | `100.00%` | `0` | `0` | `351.4s` |
| `ANAG_PRE_V5_CAT43_3M` | `7,224` | `7,224` | `100.00%` | `0` | `0` | `234.1s` |
| `ANAG_ALPH_T8_3M` | `1,344` | `1,344` | `100.00%` | `0` | `0` | `43.2s` |
| `ANAG_EVEN_T8_3M` | `1,344` | `1,344` | `100.00%` | `0` | `0` | `54.1s` |
| `ANAG_ETAO_T8_3M` | `1,344` | `1,344` | `100.00%` | `0` | `0` | `97.5s` |
| `ANAG_FIN8V_T8_3M` | `1,248` | `1,248` | `100.00%` | `0` | `0` | `92.6s` |
| **Grand Total** | **`38,160`** | **`37,846`** | **`99.1771%`** | **`0`** | **`314`** | **`5411.6s`** |

## Scope & Revisit Conditions
- **ALL `34,176 / 34,176` (`100.0000%`) `3M`-cap `CAT43`/`TOP8` E1-anagram-sound `3-Class` rules closed with `0` `CAP`!**
- `314` capped triple-hardened unbracketed rules (incl. `233` `FIN8V`) remain strictly `UNKNOWN`.
- Unbracketed non-`FLAGSHIP16`/`TOP4` `B`s, `3M`-cap on remaining `35` catalog `B`s for `ALPH/EVEN/ETAO/FIN8V`, uncoupled `(s0, s1)`, and arbitrary unstructured `B in S_83` are outside this scope.
