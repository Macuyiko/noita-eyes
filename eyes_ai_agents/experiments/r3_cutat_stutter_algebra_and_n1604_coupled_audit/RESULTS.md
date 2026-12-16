# Fixed-Destination-Slot Stutter Boundary Theorem (`Cut-at-Used-Card`, `3,577` `B`s) + Zero-Stutter Coupled `W1+E2` (`H5+W1S+H1+H6`) Audit of `N1604`/`N1605` (`N1746`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Part 1 — Fixed-Destination-Slot Stutter Boundary Theorem & Exact 4-Step Census (`3,577` `B`s)
- **Theorem (Model-Conditional on Synchronized Stutter Resynchronization):** Under any fixed-destination-slot letter move (`Cut-at-Used-Card` $\to (-a) \bmod 83$, `Reserve-Queue` $\to 82$, `Move-to-Back` $\to (82-s) \bmod 83$, `Swap(p,X)` $\to (X-s) \bmod 83$) + Space `B`, if two panels reach the same deck $P_{t+1}$ immediately after emitting unequal cards $c_{1,t} \neq c_{2,t}$, then both `(Letter, Letter)` and `(Space, Space)` are mathematically impossible (since both cards would occupy the identical slot of $P_{t+1}$):
  - **1-Step Synchronized Stutter (`E4[28] != E5[28]` with $P_{28,E4}=P_{28,E5}$ & $P_{29,E4}=P_{29,E5}$):** Forces $U_{\text{sp}} = U_{\text{let}}(p)$ for some $p \in [1..26]$ — for `Cut-at-Used-Card`, forces $B = R^{a+p}$ (purely abelian $\implies 100\%$ impossible!).
  - **4-Step Synchronized Stutter (`E1[25:29)` vs `W1[25:29)` with shared $P_{25}$ & $P_{29}$):** Forces one panel to end in Space (`B`, patterns `1110, 0110, 1010`) and the other in Letter (`R^k`, patterns `1111, 0111, 1011, 1101, 0101`), requiring an exact length-4 word identity $W_1(B, R^*) = W_2(B, R^*)$ across all `15` no-adjacent-Space pattern pairs.
- **Calibration:** `REVERSAL` (`mask=22 > 0`) and `POW_2` (`mask=18 > 0`) PASS.
- **Exact Census Results (`0.1s`):**
  - `STUTTER_4STEP_CAT43`: **`23/43 (53.49%)`** algebraically impossible (`20` affine/involutive `B`s allowed, e.g. `FARO_OUT`, `REV`, `PILES_3_FWD`).
  - `STUTTER_4STEP_NONCAT237`: **`173/237 (73.00%)`** algebraically impossible (`64` allowed).
  - `STUTTER_4STEP_PRNG10`: **`3,297/3,297 (100.00%)`** algebraically impossible (`0` allowed).
  - **Combined:** **`3,493/3,577 (97.65%)`** `B`s algebraically impossible for `Cut-at-Used-Card` under synchronized 4-step stutter resynchronization.

## Part 2 — Zero-Stutter Coupled `W1+E2` (`H5 + W1S + H1 + H6`) 4-Map Audit of `N1604` & `N1605`
- **Model & Solver:** Arbitrary unknown $P_0 \in S_{83}$, `K=27`, `no_adj=True`, `max_wlen=12`, **ZERO header assumptions**, **ZERO stutter assumptions** (`E1` not used). Stage A (`9`-panel body `[1:]`, `cap=100k`) + Stage B exact coupled `W1[29:96) + E2[34:106)` DFS (`cap=300k`) enforcing lockstep `H5` (`28` cells, `M_H5` bijection intersection), `gapW` + zero-branch `W1S` (`33` cells, `M_W1S`), and `gapE` + zero-branch `H6` (`27` cells, `M_H6`) + `H1` (`32` cells, `M_H1`) with tightened `clo_emit` local-image propagation.
- **Calibration (4/4 PASS, `status=1`):** `CALIB1 COUPLED RQ s=0 FO`, `CALIB2 COUPLED MTB s=0 FO`, `CALIB3 COUPLED SWP X=82 s=0 FO`, `CALIB4 COUPLED CUTAT a=41 FO`.

| Group | Rules | Exact `NO` | Rate | vs `N1604` | Coarse `cSAT` (`UNKNOWN`) | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `COUP_RQ_CAT43_ONLYB` | 3,569 | 3,562 | **99.80%** | +86 | 4 | 3 | 44.6s |
| `COUP_RQ_CAT43_LOCTHENB` | 3,569 | 3,568 | **99.97%** | +64 | 1 | 0 | 21.6s |
| `COUP_SWP_X82_CAT43` | 3,569 | 3,556 | **99.64%** | +37 | 2 | 11 | 17.9s |
| `COUP_SWP_X27_CAT43` | 3,569 | 3,557 | **99.66%** | +53 | 3 | 9 | 22.5s |
| `COUP_SWP_X41_CAT43` | 3,569 | 3,559 | **99.72%** | +100 | 2 | 8 | 23.9s |
| `COUP_MTB_CAT43_ONLYB` | 3,569 | 3,215 | **90.08%** | +981 | 308 | 46 | 22.7s |
| **Subtotal `N1604` `CAT43`** | **21,414** | **21,017** | **98.15%** | **+1,321** | **320** | **77** | **153.2s** |
| `COUP_CUTAT_CAT43_A1_56` | 2,408 | 2 | 0.08% | (cap 100k<400k) | 2,006 | 400 | 28.9s |
| `COUP_CUTAT_CAT43_CTB28` | 1,204 | 2 | 0.17% | (cap 100k<400k) | 977 | 225 | 3.4s |
| `COUP_CUTAT_ALL3577_A41` | 3,577 | 0 | 0.00% | (1-card fanout) | 3,577 | 0 | 0.3s |
| **Part 2 Grand Total** | **28,603** | **21,021** | **73.4923%** | — | **6,880** | **702** | **206.0s** |

## Scope & Limitations
- Part 1 stutter exclusions are explicitly **model-conditional** on synchronized stutter resynchronization ($P_{t+1,1} = P_{t+1,2}$).
- Part 2 makes ZERO stutter/header assumptions and closes `CAT43` Reserve-Queue to `99.80%` (`ONLYB`, only `4` coarse survivors) / `99.97%` (`LOCTHENB`, only `1` coarse survivor), `CAT43` `Swap(p,X)` to `99.64–99.72%` (`7` total coarse survivors across `X=82,27,41`), and `CAT43` `Move-to-Back` to `90.08%` (`+981` new exact `NO`s).
- For `Cut-at-Used-Card` at `a=15..56` (e.g. `a=41`), 1-card mask propagation still saturates within 3 consecutive letters even with coupled `H5+W1S+H1+H6`; zero-stutter refutation requires a pairwise-difference or full-`p_t` / word-sum-rotation `R^{S_word}` solver. All `cSAT` and `CAP` cases remain strictly `UNKNOWN`.
