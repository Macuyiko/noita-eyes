# N1271: Silent / Unemitted Space R3 Sweep (`S1`, `S4`, `S3`; Plain `K=26/29` and `OMIT_PREV K=26` Viable Band, 23,994 Rules)

## 1. Model & Motivation
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** Unemitted/silent word-boundary space R3 (`if c == ' ': P <- P o B; continue` — space never emits a ciphertext symbol, so **every** emitted symbol is drawn from the letter alphabet `{0..K-1}` with no disjoint `TRIG={0}` slot). Three exact update orders:
  - **`S1`**: `U0 = R^s`, `U1 = R^s o B` (post-letter rotate then silent space `B`)
  - **`S4`**: `U0 = R^s`, `U1 = B o R^s` (silent space `B` then pre-letter rotate `R^s`)
  - **`S3`**: `U0 = R^s`, `U1 = B` (silent space replaces `R^s` on word end)
- **Solver:** 24-thread Numba arbitrary-deck (`P_0 in S_83`) Cluster-1 solver (`scratch/r3_silent_space_numba.py`), full 4-map (`H5 + W1S + H1 + H6`, `[1:]` head-shift safe for `OMIT_PREV`) + strict 1-to-1 slot distinctness + `W1[63:93)` replay, bracketed `E1/W1` diff word boundaries (`z[28]=z[32]=z[36]=1`), `max_wlen=12`, `500k` node cap.
- **Calibration:** All 4 arbitrary-`P_0` planted witnesses (`S1 K=26`, `S4 K=26`, `S3 K=26`, `S1 OMIT K=26`) recovered `status=1`.

## 2. Results (`2,349.3s` total, `5.54B` nodes)
| Regime | Rules | NO | SAT | CAP | Nodes | Time |
|---|---:|---:|---:|---:|---:|---:|
| `S1_PLAIN_K26` (`43 B x 82 s`) | 3,526 | 3,420 | 0 | 106 | 367,102,998 | 97.84s |
| `S4_PLAIN_K26` (`43 B x 82 s`) | 3,526 | 3,428 | 0 | 98 | 369,623,834 | 157.57s |
| `S3_PLAIN_K26` (`43 B x 82 s`) | 3,526 | 3,416 | 0 | 110 | 367,651,556 | 171.78s |
| `S1_PLAIN_K29` (`43 B x 82 s`) | 3,526 | 1,323 | 0 | 2,203 | 1,345,843,061 | 627.80s |
| `S4_PLAIN_K29` (`43 B x 82 s`) | 3,526 | 1,305 | 0 | 2,221 | 1,358,932,231 | 624.99s |
| `S3_PLAIN_K29` (`43 B x 82 s`) | 3,526 | 1,382 | 0 | 2,144 | 1,324,797,494 | 545.71s |
| `S1_OMIT_K26_V22` (`43 B x 22 viable s`) | 946 | 945 | 0 | 1 | 136,681,653 | 33.62s |
| `S4_OMIT_K26_V22` (`43 B x 22 viable s`) | 946 | 946 | 0 | 0 | 135,254,989 | 32.08s |
| `S3_OMIT_K26_V22` (`43 B x 22 viable s`) | 946 | 945 | 0 | 1 | 135,881,592 | 57.87s |
| **Total** | **23,994** | **17,110** | **0** | **6,884** | **5,541,769,408** | **2,349.3s** |

- **Zero SAT** across all `23,994` rules, including `2,836 / 2,838` proven `NO` (`2 CAP`) across all three `OMIT_PREV K=26` lag-viable silent-space regimes.
