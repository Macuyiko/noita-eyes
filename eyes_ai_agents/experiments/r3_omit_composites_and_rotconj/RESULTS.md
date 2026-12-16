# N1280: `OMIT_PREV` 2-Shuffle Products `B_1 o B_2` (`1,631` perms) and All `82` Cyclic Trigger-Slot Conjugates `R^{-j} o B o R^j` (`3,281` perms) Sweep (`275,072` Rules)

## 1. Scope & Motivation
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** `N1238` only tested `B_1 o B_2` under Plain `K=27` (which `N1254` showed has `0/82` short-lag viable strides), and `N1235` only tested 5 non-zero trigger-slot layouts under Plain. Here we sweep BOTH families under **`OMIT_PREV`** across all `28` lag-viable strides `s in {9..22, 61..74}` at `K=27` and `K=37` (with automatic strict verification via `verify_strict_omit`: full 4-map `H5+W1S+H1+H6` + 1-to-1 slot distinctness + `W1[63:93)` replay on every loose hit).
- **Calibration:** Planted arbitrary-`P_0` `OMIT_PREV` product `s=14 K=27` (`seed=200`) recovered `status=1` (`4,875` nodes, `227` leaves).

## 2. Results (`3,138.1s` total, 24-thread Numba)
| Regime (`28` viable strides `{9..22, 61..74}`) | Rules | Strict NO | Loose SAT | Strict SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PROD_OMIT_K27_V28` (`1,631 B1*B2`) | 45,668 | 45,668 | 0 | 0 | 0 | 168.95s |
| `PROD_OMIT_K37_V28` (`1,631 B1*B2`) | 45,668 | 45,668 | 0 | 0 | 0 | 737.50s |
| `CONJ_OMIT_K27_V28` (`3,281 R^-j*B*R^j`) | 91,868 | 91,868 | 0 | 0 | 0 | 240.02s |
| `CONJ_OMIT_K37_V28` (`3,281 R^-j*B*R^j`) | 91,868 | 91,868 | 3 | 0 | 0 | 1,991.62s |
| **Total** | **275,072** | **275,072** | **3** | **0** | **0** | **3,138.1s** |

- All `3` loose hits in `CONJ_OMIT_K37_V28` strictly refuted `st=0, hits=0`:
  - `REV@j23 s=9`: `127,771` nodes, `16,045` leaves -> `0` strict hits
  - `REV_HALF0@j2 s=9`: `63,783` nodes, `2,973` leaves -> `0` strict hits
  - `REV_HALF1@j55 s=12`: `70,953` nodes, `542` leaves -> `0` strict hits
- **`275,072 / 275,072` (`100.00%`) strictly proven `NO` with `0 CAP`.**
