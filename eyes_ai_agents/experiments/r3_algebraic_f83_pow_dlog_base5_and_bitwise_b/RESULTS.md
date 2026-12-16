# N1587 — Domain-Native Base-5 Eye-Trigram Digit Ops, Finite-Field `F_83` Power & Primitive-Root Exponential/Discrete-Log Maps, & Bitwise/Gray/XOR/cchecksum `B`s (`2,480 B` Across 6 Modes: `385,259/385,260 = 99.9997%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `no_adj=True`. Constructs **`2,480` unique domain-native & algebraic `B`s** (`core = 221`, Pull & Scatter):
  1. **Base-5 Eye-Trigram Digit Permutations (`x = 25*d0 + 5*d1 + d2`):** Affine/swap/complement/transpose ops on `(d1, d2)` over `[0..74]` (tail `[75..82]` fixed/reversed), `d0` cyclic shifts, and all `6` `(d0, d1, d2)` digit permutations + flips compressed in-order from `0..124` onto `0..82`.
  2. **Finite-Field `F_83` Bijective Power & Primitive-Root Exponential/Discrete-Log Maps:** `((x + a)^e + b) % 83` across all `40` coprime odd exponents `gcd(e, 82) = 1`, plus `g^x % 83` (and `g^{x+1}`) across all `40` primitive roots `g` of `F_83^*` (and discrete-log inverses).
  3. **Bitwise / Gray-Code / Bit-Reversal / XOR-Involution / `RS02 F1` `cchecksum`-Sort `B`s:** 7-bit bit-reversal, Gray code, bit-rotations, all `127` XOR masks (valid involutions & compressed orders), and `((x*x + c) ^ k)` rank-sorts (incl. `4141, 52149`).
  - Swept across Plain `K=27` (`32s`), `ASCII-32` (`32s`), `OMIT_PREV` (`22s`), `UNB0` (`max_wlen=0`, `32s`), `PRE-STEP` (`32s`), and `3-Class VOWELS_5` (`221 core B x 6 rels x 10 core s = 13,260` rules, bracketed `d=0,3,8`, `cap=300k`).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 BASE5 swap(d1,d2)  ]`: `status=1`
  - `[CALIB2 F83 x^3 PRE-STEP   ]`: `status=1`
  - `[CALIB3 F83 2^x 3-Class V5 ]`: `status=1`

## Results (`1,467.0s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ALG_B5_BIT_PLAIN_32S` | 79,360 | 79,360 | 100.00% | 0 | 0 | 208.8s |
| `ALG_B5_BIT_ASCII32_32S` | 79,360 | 79,360 | 100.00% | 0 | 0 | 268.6s |
| `ALG_B5_BIT_OMIT_22S` | 54,560 | 54,560 | 100.00% | 0 | 0 | 425.6s |
| `ALG_B5_BIT_UNB0_32S` | 79,360 | 79,360 | 100.00% | 0 | 0 | 1.8s |
| `ALG_B5_BIT_PRE_32S` | 79,360 | 79,360 | 100.00% | 0 | 0 | 274.8s |
| `ALG_B5_BIT_CORE_3CV5` | 13,260 | 13,259 | 99.99% | 0 | 1 | 204.1s |
| **TOTAL** | **385,260** | **385,259** | **99.9997%** | **0** | **1** | **1,467.0s** |

## Takeaways & Scope Boundaries
- Achieves **`385,259 / 385,260` (`99.9997%`) exact `NO`, `0` SAT, only `1` CAP** across all `2,480` Base-5 eye-trigram, `F_83` power/primitive-root exponential/discrete-log, and bitwise/Gray/XOR/cchecksum `B`s.
- Unbracketed `3-Class`, non-core `3-Class`, `1` `CORE_3CV5` CAP, and arbitrary unstructured `B` remain outside scope.
