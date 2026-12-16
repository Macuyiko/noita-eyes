# Experiment Results: Two-Layer Separated-Responsibility Ciphers — Unguarded `82`-Card Right-Action Layer 1 + Unique `S_82`-Equivariant No-Double Outer Deck `swap(outer[y], outer[82])` Layer 2

**Ledger ID:** `N2252`
**Script:** `r3_two_layer_82card_plus_hidden_swap83_exact.py` (+ lag-transform & peeled-SNF diagnostics)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).

## Motivation & Structural Theorems
1. **Classification Theorem:** Among all stateful `83`-card outer deck updates `outer_{t+1} = outer_t o sigma_{y_t}` (`c_t = outer_t[y_t]`, `y_t in {0..81}`) that are `S_82`-equivariant (`phi o sigma_y o phi^{-1} = sigma_{phi(y)}`), `sigma_y = (y, 82)` (`swap(outer[y], outer[82])`) is the **unique** non-trivial solution (`C_{S_83}(S_81) = {id, (y, 82)}`). Because `outer_t` evolves by non-commuting products in `S_83`, this breaks out of `AGL(1, 83)` and all `205+` primitive-group obstructions.
2. **Lag-Fingerprint Physics:** Forward simulations (`25` trials, English Zipf `K=27`) show that `82`-card `s = 27` (`3 * 27 = 81 ≡ -1 mod 82`) + `swap(outer[y], outer[82])` closely matches the corpus's `[0, 5, 9, 26, 11, 12, 12, 11]` (`ABAB=0`) lag profile (`L1_2C_R27_B82 + swap82`: `[0.0, 1.9, 5.6, 20.9, 6.0, 10.3, 12.8, 11.6], ABAB=0.00`), whereas single-layer `83`-card decks either peak at `lag 3` (`s=28`: `[0.0, 0.0, 31.3, 8.9, ...]`) or leak doubles (`s=21`: `lag1=7.6`).
3. **Exact Blind Peel-Off & Peeled Abelian/Dihedral Obstruction:** Peeling `swap(outer[y], outer[82])` starting directly at `W1[33]` (known hidden card `W1[32]`) and `E2[39]` (known hidden card `E2[38]`) eliminates `outer_0` and `h_0` completely under independent initial `82`-card decks $(P_{1, W33}, P_{1, E38}) \in S_{82}^2$, yielding four exact shifted peeled bijections (`W1S[1:]` len `32`, `H5[5:]` len `23`, `H6[1:]` len `26`, `H1[1:]` len `31`).
   - Peeled Abelian SNF across all `82` shared `h_0` and all `6,724` independent `(hW, hE)` pairs: **`0 / 6,724`** non-unit quotients.
   - Peeled Dihedral `D_m` SNF across all `82` shared `h_0`: **`0 / 82`** non-unit quotients.

## Mandatory Direct 2-Layer Planted Arbitrary-$(P_{1,0}, P_{2,0}) \in S_{82} \times S_{83}$ Calibrations (`3/3` PASS!)

Each calibration encrypted through **both** random decks (`P1_0 in S_82`, `P2_0 in S_83`), confirmed `0` raw doubles, blindly peeled Layer 2 without knowing `P1_0`, `P2_0`, or `h_0`, and verified exact recovery with independent `82`-card physical deck replay (`[0,0]` + `20`-letter run):

| Calibration | Layer-1 (`82`-card) + Layer-2 (`swap(y,82)`) | Strict (`w12, noadj`) | ZFREE 2-Layer Exact |
|---|---|---:|---:|
| `CALIB1_2L_2C_R27_DUAL` | `2`-Class `82`-card `(R^27, Mongean82) + swap(y,82)` | `0` (PASS) | **`1` (`s2=119`, PASS)** |
| `CALIB2_2L_MTF_R27_DUAL` | `26`-op `82`-card `(MTF o R^27, Milk82) + swap(y,82)` | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB3_2L_SWP0_R1_DUAL` | `26`-op `82`-card `(Swap(p,0) o R^1 [small stride!], Mongean82) + swap(y,82)` | `0` (PASS) | **`1` (`s2=1`, PASS)** |

## Exact Sweep Results (`6,902.9s` total, `19,543` rules, ZERO guard/no-double restriction on Layer 1)

| Slice | Description | Mode | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Leaks Refuted | Time |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_2L_26OP_SWP_RQ_ALL81S` | `{Swap(p,0/26/81), RQ82}` x **ALL `81` strides `s=1..81`** x `32` `B82` | `ZFREE` | `10,368` | **`10,368`** | **`100.00%`** | `0` | **`0`** | `0` | `146.4s` |
| `P2_2L_26OP_MOVE_16S` | `{MTF(0), Move(p->13/81)}` x `16` strides (incl. `27, 55, 1, 2, 3`) x `32` `B82` | `ZFREE` | `1,536` | **`1,501`** | **`97.72%`** | `0` | `35` | `379,127` | `3,078.7s` |
| `P3_2L_2C_ZR31S_B48` | `2`-Class `s=26..56` (incl. `27, 55`) x `48` diverse non-affine `B82` | `ZFREE` | `1,488` | `926` | `62.23%` | `0` | `562` | `287,546` | `1,985.7s` |
| `P4_2L_2C_ZR31x81_ROTS` | `2`-Class pure rotation pairs `(R^s, R^{s0})`, `s=26..56`, `s0!=s` | `ZFREE` | `2,480` | **`2,461`** | **`99.23%`** | `0` | `19` | `222` | `583.2s` |
| `P5_2L_2C_SINGLESWAP_ZR31` | Single-swap binary `(R^s, R^s o Swap(0, d))`, `s=26..56`, `d=1..41` | `ZFREE` | `1,271` | `1,133` | `89.14%` | `0` | `138` | `0` | `606.2s` |
| `P6_2L_2C_SMALL50S_W12` | `2`-Class **ALL `50` small/overlapping strides `1..25, 57..81`** x `48` `B82` | `w12,noadj` | `2,400` | **`2,400`** | **`100.00%`** | `0` | **`0`** | `191,003` | `473.4s` |
| **GRAND TOTAL** | **Two-Layer `82`-Card Layer-1 + `swap(outer[y], outer[82])` Layer-2** | — | **`19,543`** | **`18,789`** | **`96.1418%`** | **`0`** | **`754`** | **`857,898`** | **`6,902.9s`** |

## Scope & Interpretation
- Despite the remarkably strong lag-curve match of `s = 27` `82`-card Layer-1 + `swap(outer[y], outer[82])` Layer-2, exact blind peel-off + `W1S`-first full-$p_t$ / bipartite-matching physical deck replay yields **`18,789 / 19,543 (96.1418%)` exact `NO`, `0` `TRUE_SAT`**, including **`100.00%` zero-CAP closure** of all `10,368` `82`-card `Swap(p,0/26/81) + RQ82` rules across all `81` strides and all `2,400` small-stride (`1..25, 57..81`) `2`-class rules!
- All `754` `CAP`s (notably `562` in `ZFREE` `P3` and `138` in `ZFREE` `P5`) remain strictly `UNKNOWN`. Does not exclude `C_82`-equivariant outer decks (`swap(y, 82) o R^k_{82}`, `swap(y, 82) o swap(y-1, y+1)` with unknown `outer_0`), `3`-class/`4`-class `82`-card Layer-1, or non-Cluster-1 alignments.
