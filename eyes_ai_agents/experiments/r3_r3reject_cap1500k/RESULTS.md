# N1540: `10x` High-Cap (`cap=1.5M`) Closure of Petri `R3` Reject-and-Step-Again Anti-Repeat XGAK

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, Petri Purho's `R3` Reject-and-Step-Again anti-repeat idiom (`while (c == prev_c) step again`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, `max_col=3`, **`node_cap=1,500,000`** (`10x` `N1502`'s `150k`), across ALL `43` catalog `B` x ALL `82` strides `s in 1..82` = `3,526` x `2` = `7,052` rules (`569.9s`):
  - **Variant A (`EXTRA_RS`):** on `c == prev_c`, `P <- P o R^s`, `c = P[p]`.
  - **Variant B (`EXTRA_B`):** on `c == prev_c`, `P <- P o B`, `c = P[p]`.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (With Real Collisions)
- `CALIB R3 EXTRA_RS (s=14, MONGEAN_0, cols W1=4 E2=4)`: **`status=1`** (PASS)
- `CALIB R3 EXTRA_B  (s=14, FARO_OUT, cols W1=4 E2=4)`: **`status=1`** (PASS)

## Results
| Variant | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Small-`|s|` (`[1..25]U[58..82]`) `NO` | Prior `N1502` (`150k`) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `R3_EXTRA_RS_1.5M` | 3,526 | 3,351 (95.04%) | 0 | 175 | 1,975/2,150 (91.9%) | 63.50% | 264.5s |
| `R3_EXTRA_B_1.5M` | 3,526 | 3,089 (87.61%) | 0 | 437 | 1,713/2,150 (79.7%) | 49.29% | 305.4s |
| **Total (`N1540`)** | **7,052** | **6,440 (91.32%)** | **0** | **612** | **3,688/4,300 (85.8%)** | **56.40%** | **569.9s** |

## Scope Boundaries / Revisit Conditions
- Closed `2,463` of `N1502`'s `3,075` prior `CAP`s (`56.40% -> 91.32%` exact `NO`).
- The remaining `612` `CAP` rules (`175` `EXTRA_RS`, `437` `EXTRA_B`) remain `UNKNOWN` (not excluded).
- `max_col > 3`, `K != 27`, double-space, non-catalog `B`, and alternative collision steps (`EXTRA_R1`) remain outside scope.
