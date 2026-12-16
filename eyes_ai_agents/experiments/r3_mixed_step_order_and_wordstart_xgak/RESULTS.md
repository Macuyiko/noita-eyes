# N1555: Mixed Step-Order (`Space=PRE/Letter=POST` & `Letter=PRE/Space=POST`, 2-Class & 3-Class) & Word-Start Special-Step XGAK (`249,703/249,728 = 99.9900%` NO)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_mixed_step_order_and_wordstart_xgak.py`.
- **Models (0% previously tested)**:
  1. **Part 1 — Mixed Step-Order XGAK** (strictly distinct from both all-POST-STEP and all-PRE-STEP!):
     - `MIXED_SP_PRE` (`Space=PRE-STEP, Letter=POST-STEP`: `if sp: P <- P o B; emit P[0] else: emit P[p]; P <- P o U_let`): automatically guarantees zero Space$\to$Letter repeats for every $B \in S_{83}$! Exact shifted-mask gauge: `SP = {B[0]}`, `ORD = [1..26]` (or unshifted `V5/C0` in 3-Class).
     - `MIXED_LET_PRE` (`Letter=PRE-STEP, Space=POST-STEP`: `if sp: emit P[0]; P <- P o B else: P <- P o U_let; emit P[p]`): automatically guarantees zero Letter$\to$Space repeats for every $B \in S_{83}$! Exact shifted-mask gauge: `SP = {0}`, `ORD = (1..26)+s` (or shifted `(V5+sv)%83, (C0+sc)%83` in 3-Class).
     - **2-Class Scope**: `3,577` unique $B$ (`43` catalog + `237` `NONCAT237` + `3,297` `PRNG10` incl. Noita LuaJIT 2.1) $\times$ all `32` zero-repeat strides `[26..57]` $\times 2$ mixed orders = **`228,928`** rules (`cap=150k`).
     - **3-Class Scope**: `4` partitions (`VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`) $\times$ `TOP8 B` $\times 6$ natural `(s0,s1)` rels $\times 28s$ `[29..54] U {27, 56}` $\times 2$ mixed orders = **`10,752`** rules (bracketed `d=0,3,8`, `cap=300k`).
  2. **Part 2 — Word-Start (`wl == 0`, First-Letter-of-Word) Special-Step XGAK**:
     - Space (`p==0`) $\to B$, `wl=0`; first letter of word (`wl==0`) $\to U_{\text{start}}$ (`R^{s_1}` or `B_{\text{start}}`), `wl=1`; subsequent letters (`wl>=1`) $\to R^{s_0}$ (`wl += 1`). Both `init_at_start in {0, 1}` tested, zero `d=0,3,8` pinning, `cap=200k`.
     - Scope: `43` catalog $B \times 6$ rels $\times 32s$ (`8,256`) + `56` `TOP8` ordered `(B_start, B_sp)` pairs $\times 32s$ (`1,792`) = **`10,048`** rules.

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (100% Pass — 5/5)
- `[CALIB MIXED_SP_PRE  2C PRNG  s27]`: **`status=1`**
- `[CALIB MIXED_LET_PRE 2C M0    s35]`: **`status=1`**
- `[CALIB MIXED_SP_PRE  3C V5 FO    ]`: **`status=1`**
- `[CALIB MIXED_LET_PRE 3C V5 M0    ]`: **`status=1`**
- `[CALIB WORD_START (M0, FO) s27   ]`: **`status=1`**

## Results (`1,013.1s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MIX2C_SP_PRE_32S` (`3,577 B x 32s`) | 114,464 | 114,464 | 100.00% | 0 | 0 | 348.0s |
| `MIX2C_LT_PRE_32S` (`3,577 B x 32s`) | 114,464 | 114,464 | 100.00% | 0 | 0 | 368.7s |
| `MIX3C_SPPRE_V5` | 1,344 | 1,344 | 100.00% | 0 | 0 | 54.3s |
| `MIX3C_SPPRE_ALPH` | 1,344 | 1,340 | 99.70% | 0 | 4 | 24.8s |
| `MIX3C_SPPRE_EVEN` | 1,344 | 1,344 | 100.00% | 0 | 0 | 24.8s |
| `MIX3C_SPPRE_ETAO` | 1,344 | 1,333 | 99.18% | 0 | 11 | 33.1s |
| `MIX3C_LTPRE_V5` | 1,344 | 1,344 | 100.00% | 0 | 0 | 32.3s |
| `MIX3C_LTPRE_ALPH` | 1,344 | 1,344 | 100.00% | 0 | 0 | 34.4s |
| `MIX3C_LTPRE_EVEN` | 1,344 | 1,343 | 99.93% | 0 | 1 | 35.8s |
| `MIX3C_LTPRE_ETAO` | 1,344 | 1,335 | 99.33% | 0 | 9 | 34.6s |
| `WSTART_RS_43B` | 8,256 | 8,256 | 100.00% | 0 | 0 | 21.9s |
| `WSTART_B_TOP8P` | 1,792 | 1,792 | 100.00% | 0 | 0 | 0.6s |
| **Total** | **249,728** | **249,703** | **99.9900%** | **0** | **25** | **1,013.1s** |

## Scope & Caveats
- **`249,703/249,728 (99.9900%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`** (including `100.00%` on all `228,928` 2-Class Mixed Step-Order rules and all `10,048` Word-Start rules).
- **`25` `CAP`** rules (all in `MIX3C` `ALPH`/`EVEN`/`ETAO`) remain strictly **`UNKNOWN`**.
- Unbracketed `3-Class` Mixed Step-Order, `OMIT_PREV`, double-space, `K != 27`, and untested $B$ outside `Cat43 + NonCat237 + PRNG10` remain outside scope.
