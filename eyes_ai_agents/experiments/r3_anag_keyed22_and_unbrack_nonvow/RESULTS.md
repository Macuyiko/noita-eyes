# N1599 — Wave 3 E1-Anagram-Sound `3-Class` Reopening: All `22` Keyed-Alphabet Vowel Orderings (`29,479/29,568 = 99.70%`) & Triple-Hardened Zero-Bracketing + E1-Anagram-Sound `ALPH/EVEN/ETAO` (`1,892/2,016 = 93.85%`; Total `31,371/31,584 = 99.3256%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7`, `no_adj=True`, `max_wlen=12`, `6 rels x 28s [29..54]U{27,56}`.
- **Mandatory Dual Recovery Checks (`2/2` PASS):**
  - `CALIB1 KEYED QWERTY ANAG`: `old_strict = 0`, `new_anag_union = 1` (**PASS**).
  - `CALIB2 UNBRACK+ANAG ALPH` (letters at `d=0,3,8` + anagrammed `E1/W1`): `old_unbrack = 0`, `new_anag_unbrack = 1` (**PASS**).

## Results (`3918.1s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `ANAG_KEYED_VOWELS_22` | All `22` non-alphabetical/keyed vowel orderings x `TOP8` (`cap=400k`) | `29,568` | `29,479` | `99.70%` | `0` | `89` | `1227.9s` |
| `ANAG_UNBR_ALPH_T4_12M` | **ZERO `d=0,3,8` + E1-Anagram-Sound** `ALPH_HALVES` (`TOP4`, `cap=12M`) | `672` | `657` | `97.77%` | `0` | `15` | `656.1s` |
| `ANAG_UNBR_EVEN_T4_12M` | **ZERO `d=0,3,8` + E1-Anagram-Sound** `EVEN_ODD` (`TOP4`, `cap=12M`) | `672` | `638` | `94.94%` | `0` | `34` | `840.4s` |
| `ANAG_UNBR_ETAO_T4_12M` | **ZERO `d=0,3,8` + E1-Anagram-Sound** `ETAOIN6` (`TOP4`, `cap=12M`) | `672` | `597` | `88.84%` | `0` | `75` | `997.5s` |
| **Total** | | **`31,584`** | **`31,371`** | **`99.3256%`** | **`0`** | **`213`** | **`3918.1s`** |

## Key Takeaway & Scope Boundary
- Reopens and closes `99.70%` (`29,479/29,568`, `0` SAT, `89` CAP) of all `22` keyed-alphabet / non-alphabetical `3-Class` vowel orderings (`N1575`) with full E1/W1 anagram soundness.
- Combined with `N1598` (`ANAG_UNBRACK_V5_T4_12M`: `664/672`), **ALL 4 `K=27` partitions (`V5/ALPH/EVEN/ETAO`) across `TOP4 B` reach `2,556/2,688 (95.09%)` exact `NO`, `0` SAT, `132` CAP with BOTH ZERO `d=0,3,8` space pinning AND 100% E1-anagram soundness!**
- **Boundaries:** `213` `CAP` rules remain `UNKNOWN`; unbracketed non-`TOP4` `B`, untested keyed alphabets, `max_adj_sp>=2`, and arbitrary unstructured `B` remain outside scope.
