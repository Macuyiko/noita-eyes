# N1553: Multi-Band Word-Position Homophonic Deck & Word-Length-Parity / Mod-3 Space-Shuffle XGAK (`33,896/33,896 = 100.0000%` NO, `0` CAP)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_multiband_homophonic_and_wlen_b.py`.
- **Models (0% previously tested)**: Two word-position / homophonic deck XGAK families over arbitrary $P_0 \in S_{83}$ (Plain `K=27`, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`, ALL starting word-phases `init_ph in [0..lcm(M, K_B))` tested, **ZERO `d=0,3,8` pinning**, `cap=200k`):
  1. **Family 1 — Multi-Band Word-Position Homophonic Deck**:
     - Letter at word-index `wl` emits $c = P[(p + \text{stride} \cdot (\text{wl} \bmod M)) \bmod 83]$ and steps $P \leftarrow P \circ R^s$, `wl += 1`.
     - Space emits $c = P[0]$ (`SP0`) or $P[(\text{stride} \cdot (\text{wl} \bmod M)) \bmod 83]$ (`SPB`), steps $P \leftarrow P \circ B$, resets `wl = 0`.
     - Disjoint bands guarantee zero adjacent repeats even at `s = 0..25`! Tested across **ALL `43` catalog $B \times$ ALL `82` strides `s in [1..82]`** (`3,526` rules per configuration).
  2. **Family 2 — Word-Length-Parity / Mod-3 Space Shuffle ($B_{\text{wl} \bmod K_B}$)**:
     - Space after a word of length `wl` applies $B_{\text{wl} \bmod 2}$ (even vs odd word length) or $B_{\text{wl} \bmod 3}$.
     - Tested BOTH with **`U_letter = id` (`s = 0`, ZERO deck rotation on letters!)** + 3-Band Homophonic (non-commuting $(B_0, B_1)$ / $(B_0, B_1, B_2)$!) AND with **`U_letter = R^s`** (1-Band Plain `s in [26..57]` & 3-Band `s in [1..82]`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 4/4)
- `[CALIB 3BAND_27_SP0 s=1 FO      ]`: **`status=1`**
- `[CALIB 2BAND_41_SPB s=5 M0      ]`: **`status=1`**
- `[CALIB WLEN2_3BAND_ID s=0 M0/FO ]`: **`status=1`**
- `[CALIB WLEN2_PLAIN s=27 FO/RV   ]`: **`status=1`**

## Results (`38.1s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3BAND_27_SP0` (`M=3`, stride 27, `43B x 82s`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 29.0s |
| `3BAND_26_SP0` (`M=3`, stride 26, `43B x 82s`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 1.7s |
| `3BAND_27_SPB` (`M=3`, stride 27, Space@band) | 3,526 | 3,526 | 100.00% | 0 | 0 | 0.9s |
| `2BAND_27_SP0` (`M=2`, stride 27, `43B x 82s`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 1.3s |
| `2BAND_41_SP0` (`M=2`, stride 41, `43B x 82s`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 1.3s |
| `2BAND_41_SPB` (`M=2`, stride 41, Space@band) | 3,526 | 3,526 | 100.00% | 0 | 0 | 0.9s |
| `WLEN2_PLAIN_32S` (`1-Band, B_{wl%2}, 32s`) | 5,920 | 5,920 | 100.00% | 0 | 0 | 0.9s |
| `WLEN2_3BAND_ID` (`43x42` pairs, `U_let=id`!) | 1,806 | 1,806 | 100.00% | 0 | 0 | 0.2s |
| `WLEN2_3BAND_RS` (`TOP8` pairs $\times 82s$) | 4,592 | 4,592 | 100.00% | 0 | 0 | 1.8s |
| `WLEN3_3BAND_ID` (`TOP8` triples + powers, `id`) | 422 | 422 | 100.00% | 0 | 0 | 0.0s |
| **Total** | **33,896** | **33,896** | **100.0000%** | **0** | **0** | **38.1s** |

## Scope & Caveats
- All **`33,896/33,896 (100.0000%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`**, **`0` `CAP`**.
- `OMIT_PREV`, double-space, `K != 27`, non-catalog $B$, other band strides / non-word-reset homophonic schedules, and `3-Class` multi-band variants remain outside scope.
