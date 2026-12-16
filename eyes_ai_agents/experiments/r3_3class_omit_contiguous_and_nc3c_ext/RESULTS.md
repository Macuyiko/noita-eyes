# N1535: Contiguous `3-Class OMIT_PREV` (All 22 Viable OMIT Strides) & Non-Commuting `3-Class` Sub-Deck/Affine `U_v`

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), bracketed `E1/W1` boundary spaces (`d=0,3,8`), `max_wlen=12`:
  - **Part 1 (First-Ever `3-Class OMIT_PREV` on 5 Contiguous Partitions, `cap=500k`):** Under `OMIT_PREV`, contiguous classes `[lo..hi]` dilate by `+1` to `[lo..hi+1]` (overlapping adjacent classes on only 1 slot instead of 9/10 slots on scattered vowels!). Tested across `TOP8` catalog `B` x `6` natural `(s0,s1)` relations x ALL `22` `VIABLE_OMIT_STRIDES = [9..19] U [64..74]` (`1,056` rules x `5` = `5,280` rules):
    - `OMIT3C_ALPH_HLF`: `SP={0,1}, C1=[1..14], C0=[14..27]` (`r0=6, r1=6`)
    - `OMIT3C_VOW_FRNT`: `SP={0,1}, C1=[1..6],  C0=[6..27]`  (`r0=5, r1=3`)
    - `OMIT3C_VOW_BACK`: `SP={0,1}, C0=[1..22], C1=[22..27]` (`r0=5, r1=3`)
    - `OMIT3C_ETAO6_FR`: `SP={0,1}, C1=[1..7],  C0=[7..27]`  (`r0=6, r1=5`)
    - `OMIT3C_THIRDS9`:  `SP={0,1}, C1=[1..10], C0=[10..27]` (`r0=6, r1=5`)
  - **Part 2 (Non-Commuting `3-Class VOWELS_5`, zero-commutation direct store `MAX_AE=10,000`, `vr<=3, cr<=5`, `s in [29..54]`):**
    - `NC3C_SWPV_1.5M`: `N1528` `NC3C_SWAP_VOWEL` `cap=1.5M` finisher (`910` rules).
    - `NC3C_UV_SUBROT`: `U_v` = sub-deck rotations `FIX_SP0 [1..83)`, `ROT_K26 [1..27)`, `ROT_K27 [0..27)` x `TOP4 B` x `26 s_c` (`2,080` rules, `cap=500k`).
    - `NC3C_UV_AFFINE`: `U_v(x) = (a*x + b) mod 83` (`a in {2,3,5,7,13,41,82}, b in {0,1,s,2s,-s}`) x `TOP4 B` x `26 s_c` (`3,640` rules, `cap=500k`).
- **Total:** `11,910` arbitrary-$P_0$ 3-Class rules (`756.5s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB OMIT3C ALPH 13/26 FO` (direct `OMIT_PREV` emitter): **`status=1`** (PASS)
- `CALIB OMIT3C VOWF 15/0  RV` (direct `OMIT_PREV` emitter): **`status=1`** (PASS)
- `CALIB NC3C_AFFINE 5x+13 M0`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `OMIT3C_ALPH_HLF` (`TOP8` x `6` x `22s`) | 1,056 | 927 (87.78%) | 0 | 129 | 68.3s |
| `OMIT3C_VOW_FRNT` (`TOP8` x `6` x `22s`) | 1,056 | 1,017 (96.31%) | 0 | 39 | 27.9s |
| `OMIT3C_VOW_BACK` (`TOP8` x `6` x `22s`) | 1,056 | 1,019 (96.50%) | 0 | 37 | 28.4s |
| `OMIT3C_ETAO6_FR` (`TOP8` x `6` x `22s`) | 1,056 | 964 (91.29%) | 0 | 92 | 30.5s |
| `OMIT3C_THIRDS9` (`TOP8` x `6` x `22s`) | 1,056 | 943 (89.30%) | 0 | 113 | 32.2s |
| `NC3C_SWPV_1.5M` (`N1528` `cap=1.5M` closure) | 910 | 910 (100.00%) | 0 | 0 | 73.6s |
| `NC3C_UV_SUBROT` (`TOP4` x `20 U_v` x `26s`) | 2,080 | 1,913 (91.97%) | 0 | 167 | 156.6s |
| `NC3C_UV_AFFINE` (`TOP4` x `35 aff` x `26s`) | 3,640 | 1,354 (37.20%) | 0 | 2,286 | 339.0s |
| **Total (`N1535`)** | **11,910** | **9,047 (75.96%)** | **0** | **2,863** | **756.5s** |

## Scope Boundaries / Revisit Conditions
- `2,863` `CAP` rules (`410` in `OMIT3C`, `167` in `NC3C_UV_SUBROT`, `2,286` in `NC3C_UV_AFFINE`) remain `UNKNOWN` (not excluded).
- `NC3C_SWPV_1.5M` closed all `101` prior `CAP`s from `N1528` (`910/910 = 100.00% NO`).
- Non-contiguous `OMIT_PREV` partitions (which require exact `prev_c` conditioning), unbracketed `d=0,3,8`, and non-`TOP4`/`TOP8` `B` remain outside scope.
