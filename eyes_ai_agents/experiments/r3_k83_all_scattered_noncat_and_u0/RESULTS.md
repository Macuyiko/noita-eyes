# N1539: `2-Class OMIT_PREV` on Non-Cyclic `U_0` & `K=83` / All-Scattered-Subset Sweep

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  - **Part 1 (`2-Class OMIT_PREV` on Non-Cyclic `U_0`, `ord=[1..27], sp={0,1}`, `cap=200k` — zero-repeat even at `s=1,2`!):**
    - `OMIT_U0_FIX_SP0_T8`: `R_{[1..83)}^s` (`81s`) x `TOP8 B` = `648` rules.
    - `OMIT_U0_FIX_LAST_T8`: `R_{[0..82)}^s` (`81s`) x `TOP8 B` = `648` rules.
    - `OMIT_U0_ROTK27K26_43B`: `R_{[0..27)}^s` & `R_{[1..27)}^s` (`51s`) x all `43 B` = `2,193` rules.
    - `OMIT_U0_DUAL_RING_T4`: split-deck 2-wheel `(27|56), (1|26|56), (41|42)` x `TOP4 B` = `1,592` rules.
    - `OMIT_U0_AFFINE_T2`: `(a*x+b) mod 83` (`a=2..82, b=0..82`) x `{MONGEAN_0, FARO_OUT}` = `13,446` rules.
  - **Part 2 (`K = 83` / ALL $\binom{82}{26} \approx 2.3 \times 10^{21}$ arbitrary scattered letter subsets & ALL `K=2..83`, bracketed `d=0,3,8`, `SP={0}, ORD=[1..82]`, `cap=100k`):**
    - `K83_NONCAT237_32S`: `237` non-catalog programmer & Noita-keyword `B` (`N1525`) x `32` strides `[26..57]` = `7,584` rules.
    - `K83_U0_FIX_SP0_T4` (`324`), `K83_U0_FIX_LAST_T4` (`324`), `K83_U0_ROT_K27K26_T4` (`204`), `K83_U0_AFFINE_T2` (`a in [2..16] U {41,42,82}`, `2,988`).
- **Total:** `29,951` completely 0%-tested arbitrary-$P_0$ rules (`378.9s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB K83 SCAT27 s27 RC4:noita` (random scattered 27-subset across `[0..82]`): **`status=1`** (PASS)
- `CALIB K83 U0_AFF 5x+13 FO`: **`status=1`** (PASS)
- `CALIB OMIT U0_FIX_SP0 s=1 M0` (direct `OMIT_PREV` emitter at `s=1`): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `OMIT_U0_FIX_SP0_T8` | 648 | 648 (100.00%) | 0 | 0 | 22.4s |
| `OMIT_U0_FIX_LAST_T8` | 648 | 645 (99.54%) | 0 | 3 | 4.2s |
| `OMIT_U0_ROTK27K26_43B` | 2,193 | 1,626 (74.15%) | 0 | 567 | 36.3s |
| `OMIT_U0_DUAL_RING_T4` | 1,592 | 1,535 (96.42%) | 0 | 57 | 13.7s |
| `OMIT_U0_AFFINE_T2` | 13,446 | 13,446 (100.00%) | 0 | 0 | 103.7s |
| *Part 1 Subtotal (`OMIT_U0`)* | *18,527* | *17,900 (96.62%)* | *0* | *627* | *180.3s* |
| `K83_NONCAT237_32S` (`cap=100k`) | 7,584 | 664 (8.76%) | 0 | 6,920 | 138.4s |
| `K83_U0_FIX_SP0_T4` (`cap=100k`) | 324 | 250 (77.16%) | 0 | 74 | 1.7s |
| `K83_U0_FIX_LAST_T4` (`cap=100k`) | 324 | 85 (26.23%) | 0 | 239 | 4.8s |
| `K83_U0_ROT_K27K26_T4` (`cap=100k`) | 204 | 114 (55.88%) | 0 | 90 | 3.4s |
| `K83_U0_AFFINE_T2` (`cap=100k`) | 2,988 | 159 (5.32%) | 0 | 2,829 | 50.4s |
| **Total (`N1539`)** | **29,951** | **19,172 (64.01%)** | **0** | **10,779** | **378.9s** |

## Scope Boundaries / Revisit Conditions
- `10,779` `CAP` rules (`627` in `OMIT_U0`, `10,152` in `K83` at `cap=100k`) remain `UNKNOWN` (not excluded).
- `K=83` exclusions are conditional on bracketed `E1/W1` boundary spaces (`d=0,3,8`). Non-tested `B`s and higher `cap`s remain outside scope.
