# Extended `N1484` Always-Rotate + Elementary-Move Closure (`slide`, `2-swap`, `3-cycle` `o R^s`) & `12M`-Cap E1-Anagram-Sound `4-Class` Closure (`N1606`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Exact Cluster-1 4-map arbitrary-`P_0 in S_83` solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 — Extended `N1484` Always-Rotate + Elementary-Move Closure (`cap=150k`):**
     - Extends `N1592` (`swap(a,b) o R^s`) to **all `6,724` `slide(a -> b) o R^s`** (`K=27` Plain `32s` + `K=31` `N1484` 31-head `24s`), **`3,200` canonical disjoint `2-swap o R^s`** (`K=27` `32s`), and **`3,200` canonical `3-cycle(a,b,c) o R^s`** (`K=27` `32s`) = **`581,344` rules**.
     - By exact conjugation `phi_a(x) = a*x mod 83`, simultaneously covers ALL `41` linear strided head sets `slot(p) = a*p mod 83` (including `M2/M3 s=+-1`).
  2. **Part 2 — High-Cap (`cap=12M`, `3x–4x` `N1600`) E1-Anagram-Sound `4-Class` Closure** (Exact `<=12`-perm multiset-anagram union at `privW` & `d=4..7`, bracketed `d=0,3,8`, `5` triples x `12` strides):
     - `ANAG_4C_V5_PUNCT4_12M` (`K=31, TOP8`, `480`), `ANAG_4C_V5_DIGITS_12M` (`K=37, TOP8`, `480`), `ANAG_BAL4_THIRDS_12M` (`TOP4`, `240`), `ANAG_BAL4_MOD3_12M` (`TOP4`, `240`), + first-ever E1-anagram-sound `ANAG_BAL4_QWERTY3_12M` (`TOP4`, `240`) & `ANAG_BAL4_FREQ3_12M` (`TOP4`, `240`) = **`1,920` rules**.

## Mandatory Planted Calibrations (`3/3` PASS)
1. `CALIB1 SLIDE(9->35)oR27`: `status=1`.
2. `CALIB2 2SWAP(0,27)(9,35)oR27`: `status=1`.
3. `CALIB3 3CYC(0,9,35)oR27`: `status=1`.
*(4-Class E1-anagram-sound dual calibration `old_4c=0, new_anag_4c=1` already verified in `N1600`.)*

## Results (`2483.7s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `SLIDE_ROT_K27_PLAIN` | `215,168` | `215,168` | `100.00%` | `0` | `0` | `78.9s` |
| `SLIDE_ROT_K31_N1484` | `161,376` | `161,376` | `100.00%` | `0` | `0` | `82.5s` |
| `TWOSWAP_ROT_K27_PLAIN` | `102,400` | `102,400` | `100.00%` | `0` | `0` | `52.0s` |
| `THREECYC_ROT_K27_PLAIN` | `102,400` | `102,400` | `100.00%` | `0` | `0` | `70.7s` |
| `ANAG_4C_V5_PUNCT4_12M` | `480` | `462` | `96.25%` | `0` | `18` | `571.8s` |
| `ANAG_4C_V5_DIGITS_12M` | `480` | `321` | `66.88%` | `0` | `159` | `613.8s` |
| `ANAG_BAL4_THIRDS_12M` | `240` | `191` | `79.58%` | `0` | `49` | `229.1s` |
| `ANAG_BAL4_MOD3_12M` | `240` | `196` | `81.67%` | `0` | `44` | `260.7s` |
| `ANAG_BAL4_QWERTY3_12M` | `240` | `169` | `70.42%` | `0` | `71` | `242.4s` |
| `ANAG_BAL4_FREQ3_12M` | `240` | `165` | `68.75%` | `0` | `75` | `258.3s` |
| **Grand Total** | **`583,264`** | **`582,848`** | **`99.9287%`** | **`0`** | **`416`** | **`2483.7s`** |

## Scope & Revisit Conditions
- `416` capped `4-Class` rules remain strictly `UNKNOWN` (not excluded).
- Non-arithmetic independent head sets `H subset Z_83`, arbitrary `2-swaps`/`3-cycles` outside the `6,400` canonical moves, unbracketed `4-Class`, uncoupled `(s0,s1,s2)`, and arbitrary unstructured `B in S_83` are outside this scope.
