# N1596 — Critical Soundness Reopening of Commuting `3-Class XGAK`: Exact Prime-83 Multiset-Anagram Union Across All `43` Catalog `B`s (`V5/ALPH/EVEN/ETAO/FIN8V/SP26/ASCII-32/PRE-STEP`) & Uncoupled `TOP8` (`68,493/73,148 = 93.6362%` Exact `NO`, `0` SAT)

## Critical Soundness Discovery (Why Historical `3-Class` Solvers Needed Reopening)
- In commuting `3-Class XGAK` (`U_0 = R^{s0}`, `U_1 = R^{s1}`, `U_sp = B`), `U_0` and `U_1` **commute**. Therefore, inside the two 4-character `E1/W1` diff blocks (`privW = [25:29)` and `d=4..7 = [33:37)`), `E1` and `W1` can have **any anagrammed `(C, V)` ordering** with the same `(n_C, n_V)` multiset (e.g., `W1="four"` `CVVC` vs `E1="five"` `CVCV`, or `W1="east"` `VVCC` vs `E1="near"` `CVVC`) and still resync **100% identically** at pos `29` and pos `37`.
- Previous `3-Class` solvers (`N1516`–`N1591`) narrowed `e1_priv[i]` and `e1_h5[4..7]` using `W1`'s per-position class at `W1`'s frame `f_W[i]`, causing a genuine false negative (`old_strict = 0`) whenever `E1` and `W1` had anagrammed class patterns!
- **Exact Prime-83 Multiset-Anagram Union Fix:** Because `83` is prime and `s0 != s1`, `(n1' - n1)*(s1 - s0) == 0 mod 83` algebraically forces `n1' == n1`. At `privW` and `d=7`, we test all `<=6` multiset permutations of `E1` with `popcount == n1` at `E1`'s exact frames and take their exact union — **100% sound for all anagrammed `E1/W1` class patterns** while preserving full constraint propagation!

## Mandatory Dual Recovery Check
Planted `W1="four" (CVVC)` vs `E1="five" (CVCV)` at `privW` AND `W1="east" (VVCC)` vs `E1="near" (CVVC)` at `d=4..7` (`FARO_OUT`, `(35, 70)`, arbitrary `P_0 in S_83`):
- `DUAL CALIB ANAGRAM PLAIN`: `old_strict = 0`, `new_anag_union = 1` (**PASS** — proves both the historical blind spot and exact recovery!)
- `DUAL CALIB ANAGRAM PRESTEP`: `old_strict = 0`, `new_anag_union = 1` (**PASS**)

## Scope & Results (`2866.7s`, `cap=400,000`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`)
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).

| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `ANAG_V5_CAT43` | All `43 B x 6 rels x 28s`, `VOWELS_5` | `7,224` | `7,147` | `98.93%` | `0` | `77` | `274.9s` |
| `ANAG_ALPH_CAT43` | All `43 B x 6 rels x 28s`, `ALPH_HALVES` | `7,224` | `6,612` | `91.53%` | `0` | `612` | `258.2s` |
| `ANAG_EVEN_CAT43` | All `43 B x 6 rels x 28s`, `EVEN_ODD` | `7,224` | `6,689` | `92.59%` | `0` | `535` | `214.6s` |
| `ANAG_ETAO_CAT43` | All `43 B x 6 rels x 28s`, `ETAOIN6` | `7,224` | `6,548` | `90.64%` | `0` | `676` | `269.3s` |
| `ANAG_FIN8V_CAT43` | All `43 B x 6 rels x 26s`, Finnish `FIN8V` (`K=29`) | `6,708` | `5,213` | `77.71%` | `0` | `1,495` | `336.4s` |
| `ANAG_SP26_V5_43` | All `43 B x 6 rels x 28s`, Space-at-End (`j_sp=26`) | `7,224` | `7,133` | `98.74%` | `0` | `91` | `228.9s` |
| `ANAG_ASC32_V5_43` | All `43 B x 6 rels x 28s`, `ASCII-32` (`A..Z=[33..58]`) | `7,224` | `7,127` | `98.66%` | `0` | `97` | `254.2s` |
| `ANAG_UNCOUP_T8_V5` | `TOP8 B x` all `992` uncoupled `(s0,s1) in [26..57]^2`, `V5` | `7,936` | `7,924` | `99.85%` | `0` | `12` | `328.4s` |
| `ANAG_UNCOUP_T8_ALPH` | `TOP8 B x` all `992` uncoupled `(s0,s1) in [26..57]^2`, `ALPH` | `7,936` | `6,943` | `87.49%` | `0` | `993` | `379.5s` |
| `ANAG_PRE_V5_CAT43` | All `43 B x 6 rels x 28s`, `PRE-STEP VOWELS_5` | `7,224` | `7,157` | `99.07%` | `0` | `67` | `248.1s` |
| **Total** | | **`73,148`** | **`68,493`** | **`93.6362%`** | **`0`** | **`4,655`** | **`2866.7s`** |

## Scope Boundary
Re-establishes exact `NO` (`0` SAT) across `68,493/73,148` (`93.64%`) core `3-Class` rules with **full E1/W1 anagram soundness**. `4,655` `CAP` rules remain `UNKNOWN`; zero-bracketing (`d=0,3,8`), `NONCAT237`/`PRNG10`/`poro`, `4-Class`, `max_adj_sp>=2`, and arbitrary unstructured `B` are tested separately or remain outside scope.
