# Complete Exhaustive `CAT43 x CAT43` Two-Stage Shuffle Square (Plain, `PRE-STEP`, `K=29`, `K=31`, `ZFREE`) + All-83 Cut-Shifted & Conjugated `CAT43` (`N1758`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `cap=150k` (`200k` for `ZFREE`).
  - **Part 1 — Complete Exhaustive `CAT43 x CAT43` Two-Stage Shuffle Square:** All `1,631` unique non-rotation composite Space shuffles $B_1 \circ B_2$ ($B_1, B_2 \in \text{CAT43}$), swept across `K=27` Plain (`32` strides), `K=27` `PRE-STEP` (`32` strides), `K=29` Finnish (`26` strides), `K=31` Punct (`22` strides), and `K=27` Format-Free `ZFREE` (`no_adj=False, max_wlen=99, max_adj_trig=3`, `10` core strides).
  - **Part 2 — All-83 Cut-Shifted & Conjugated `CAT43`:** All `7,414` unique non-rotation permutations of the form $R^k \circ B$, $B \circ R^k$, and $R^k \circ B \circ R^{-k}$ across ALL `k in [0..82]` $\times 43$ `CAT43` `B`s $\times 32$ zero-repeat strides (`K=27` Plain) — simultaneously closing every cut-before/cut-after Space shuffle AND every cyclic read-window origin shift $H = [k..k+26] \bmod 83$ on all `43` `CAT43` shuffles!
- **Calibrations (3/3 PASS, `status=1`):**
  1. `CALIB1 COMP FOoM0 K27 PL` (`FARO_OUT o MONGEAN_0`, `K=27` Plain): `status=1`.
  2. `CALIB2 COMP P5oRV PRE` (`PILES_5_FWD o REV`, `K=27` `PRE-STEP`): `status=1`.
  3. `CALIB3 CONJ R17oFO K29` ($R^{17} \circ \text{FARO\_OUT}$, `K=29` Finnish): `status=1`.

## Results (`920.2s` total)

| Group | Unique `B`s | Strides / Mode | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `COMP43x43_K27_PLAIN` | 1,631 | `32` zr strides, `K=27` Plain | 52,192 | 52,192 | **100.00%** | 0 | 0 | 106.3s |
| `COMP43x43_K27_PRE` | 1,631 | `32` zr strides, `K=27` `PRE-STEP` | 52,192 | 52,192 | **100.00%** | 0 | 0 | 110.1s |
| `COMP43x43_K29_FIN` | 1,631 | `26` zr strides, `K=29` Finnish | 42,406 | 42,406 | **100.00%** | 0 | 0 | 86.3s |
| `COMP43x43_K31_P4` | 1,631 | `22` zr strides, `K=31` Punct | 35,882 | 35,882 | **100.00%** | 0 | 0 | 92.8s |
| `COMP43x43_K27_ZFREE` | 1,631 | `10` core strides, `K=27` `ZFREE` | 16,310 | 16,310 | **100.00%** | 0 | 0 | 117.5s |
| `CUT83_CONJ_CAT43_K27` | 7,414 | `32` zr strides, `K=27` Plain | 237,248 | 237,248 | **100.00%** | 0 | 0 | 388.7s |
| **Grand Total** | | | **436,230** | **436,230** | **100.0000%** | **0** | **0** | **920.2s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 `2-Class` XGAK model (`U_0 = R^s`, `U_1 = B`, arbitrary $P_0 \in S_{83}$) across the complete `CAT43 x CAT43` two-stage shuffle square (Plain, `PRE-STEP`, `K=29`, `K=31`, and format-free `ZFREE`) and all `83` cut-shifts/conjugations of `CAT43`.
- Reopen for `>= 3`-stage `CAT43` compositions, `>= 3`-Class decks, `K > 31`, or arbitrary unstructured `B`.
