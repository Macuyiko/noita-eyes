# N1600 — First-Ever E1-Anagram-Sound `4-Class XGAK` (`661/1,440`) & First-Ever `360` Noita/Finnish/Hermetic String-Keyed PRNG `B`'s in E1-Anagram-Sound `3-Class` Plain & `PRE-STEP` (`42,302/43,200 = 97.92%`; Total `42,963/44,640 = 96.2433%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`:
  - **Part 1 (`solve_4c_anag_sound`):** First-ever **E1-anagram-sound `4-Class`** solver (exact `<=12`-permutation multiset-anagram union over `(n0, n1, n2)` at `privW` and `d=4..7`, fixing the `N1583`/`N1595` `4-Class` E1-anagram blind spot!).
  - **Part 2 (`run_3c_anag_batch` & `run_3c_anag_pre_batch`):** `60` Noita/Finnish/Hermetic/dev keywords x `6` real-world generators (`LuaJIT2.1(fnv1a)`, `LuaJIT2.1(djb2)`, `Python random.seed(kw)`, `SHA256-CTR(kw)`, `RC4-KSA(kw)`, `PoroPM(fnv1a)`) -> `360` unique string-keyed `B`s x `6 rels` x `10 core s` in Plain & `PRE-STEP` `VOWELS_5` (`cap=400k`).
- **Calibrations (`2/2` PASS):**
  - `CALIB1 DUAL 4C ANAGRAM`: `old_4c = 0`, `new_anag_4c = 1` (**PASS** — proves both the `4-Class` E1-anagram blind spot and exact recovery!).
  - `CALIB2 SHA256('noita') 3C`: `status = 1` (**PASS**).

## Results (`2194.5s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `ANAG_4C_V5_PUNCT4` | E1-anagram-sound `4-Class {Cons(21),Vow(5),Sp(1),Punct(4)}` (`K=31`, `TOP8`, `cap=4M`) | `480` | `306` | `63.75%` | `0` | `174` | `265.3s` |
| `ANAG_4C_V5_DIGITS` | E1-anagram-sound `4-Class {Cons(21),Vow(5),Sp(1),Dig(10)}` (`K=37`, `TOP8`, `cap=4M`) | `480` | `130` | `27.08%` | `0` | `350` | `215.3s` |
| `ANAG_BAL4_THIRDS` | E1-anagram-sound Balanced `4-Class` Thirds (`K=27`, `TOP4`, `cap=3M`) | `240` | `108` | `45.00%` | `0` | `132` | `56.8s` |
| `ANAG_BAL4_MOD3` | E1-anagram-sound Balanced `4-Class` Mod-3 (`K=27`, `TOP4`, `cap=3M`) | `240` | `117` | `48.75%` | `0` | `123` | `67.6s` |
| `ANAG_NOITA_KW_V5` | `360` Noita/Finnish/Hermetic string-keyed `B`s, Plain `V5` (`cap=400k`) | `21,600` | `21,029` | `97.36%` | `0` | `571` | `821.1s` |
| `ANAG_NOITA_KW_PRE_V5` | `360` Noita/Finnish/Hermetic string-keyed `B`s, `PRE-STEP V5` (`cap=400k`) | `21,600` | `21,273` | `98.49%` | `0` | `327` | `621.1s` |
| **Total** | | **`44,640`** | **`42,963`** | **`96.2433%`** | **`0`** | **`1,677`** | **`2194.5s`** |

## Scope Boundary
Proves `42,302/43,200 (97.92%)` exact `NO` (`0` SAT) across `360` Noita/Finnish/Hermetic string-keyed `B`s in E1-anagram-sound `3-Class` Plain & `PRE-STEP`, and opens the first E1-anagram-sound `4-Class` exclusions (`661/1,440`). `1,677` `CAP` rules remain `UNKNOWN`; higher caps on `4-Class`, non-`V5` partitions on string-keyed `B`s, unbracketed `d=0,3,8`, and arbitrary unstructured `B` remain outside scope.
