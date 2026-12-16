# N1272: B-Independent Structured/Keyword `P_0` Screen (`21,643` Decks) and Plain C++11 `std::mt19937` (`320M` Decks)

## 1. Scope & Motivation
Complements `N1268` and `N1270` by screening **completely independently of `B`** (valid for **any** arbitrary unknown secret `B in S_83`):
1. **`21,643` non-PRNG structured `P_0` decks** (`scratch/p0_structured_b_indep_screen.py`):
   - All `6,724` affine `(a*x+b) mod 83`, identity, `REV`
   - All `43` catalog shuffles + powers `2..5` + all `B_1 o B_2` products + all `82` cyclic conjugates `R^{-j} o B o R^j`
   - All `3,321` sub-block reversals `REV[a..b]` + all `4,556` long single-card moves `MOVE(a->b, |d|>=16)`
   - All `748` sub-deck / Tamariz Mnemonica-52 / Base-5 / Base-7 / Row-39 permutations
   - `120` Noita / Finnish / English keyword-first alphabets (`KW0`, `KW1`) and 1-pass / 2-pass RC4-KSA mod 83 decks, plus inverses of every deck above
   - Tested across BOTH **Plain `R^s`** and **exact `OMIT_PREV R^s`**, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`.
2. **Plain C++11 `std::mt19937`** (`160M` seeds `0..10M` + Unix `2017-01-01..2021-10-01` × BWD & FWD Fisher-Yates = `320M` decks × `3` layouts × `2` shifts), closing the Plain counterpart of `N1270`.

## 2. Results
- **Calibration:** Planted `RC4_noita` Plain `s=35` recovered `found=True` (`hits=2`).
- **`STRUCT_PLAIN` (`21,643` `P_0` decks):** **`0` hits** (`0.00s`).
- **`STRUCT_OMIT` (`21,643` `P_0` decks):** **`0` hits** (`0.00s`).
- **`PLAIN_MT19937_BWD` (`160M` seeds):** `32` raw hits (`F2=1, F4=0`, `27.60s`).
- **`PLAIN_MT19937_FWD` (`160M` seeds):** `56` raw hits (`F2=4, F4=0`, `18.97s`).
- All `5` Plain `std::mt19937` `F2` candidates (`sun_/suits`, `way_/walk_`, `end_/ennen`, `she_/shortn`, `sen_/setti`) inspected directly -> **`0` coherent opening word pairs** (all non-space pos 6 symbols out of alphabet).
