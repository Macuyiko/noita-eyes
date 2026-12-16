# N1549: Class-Transition (`SAME` vs `FLIP`) Bigram-State XGAK (`10,752` arb-$P_0$ rules)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_class_transition_same_vs_flip_xgak.py`.
- **Model (0% previously tested)**: First-ever **Bigram-State / Class-Transition (`SAME` vs `FLIP`) XGAK** over arbitrary $P_0 \in S_{83}$ (Plain `K=27`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + E1 + W1[63:93)`, bracketed E1/W1 spaces at `d=0,3,8`, `max_wlen=12`, full 83-entry dedup, `cap=500,000`):
  - On Space (`p == 0`): $P \leftarrow P \circ B$.
  - On Letter with $\text{cls}(p_t) = \text{cls}(p_{t-1})$ (`SAME`, e.g., `C->C` or `V->V`): $P \leftarrow P \circ R^{s_{\text{same}}}$.
  - On Letter with $\text{cls}(p_t) \neq \text{cls}(p_{t-1})$ (`FLIP`, e.g., `C->V` or `V->C` syllable boundary): $P \leftarrow P \circ R^{s_{\text{flip}}}$.
  - Tested under **both** post-space conventions:
    - `SAME` (`post_sp_flip=0`): first letter after Space takes $R^{s_{\text{same}}}$.
    - `FLIP` (`post_sp_flip=1`): first letter after Space takes $R^{s_{\text{flip}}}$ (Space$\to$Letter counts as a class change).
  - All 3 starting classes `init_cls in {0, 1, 2}` before pos 25 allowed; E1 differing chars (`privW` & `d=4..7`) narrowed only to any letter (`c0|c1`) so `E1` and `W1` may have different class patterns (e.g., `CVVC` vs `VCCV`) whenever transition counts match.
- **Scope**: `4` partitions (`VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`) $\times$ `2` post-space conventions $\times$ `TOP8` flagship $B$ $\times$ `6` natural `(s_same, s_flip)` relations (`FLIP_0`, `SAME_0`, `FLIP_2x`, `FLIP_NEG`, `FLIP_p1`, `FLIP_m1`) $\times$ `28` base strides (`[29..54] U {27, 56}`) = **`10,752`** arbitrary-$P_0$ rules.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass)
Both planted calibrations used an `E1[33:37)` class pattern **different** from `W1[33:37)` (same flip count, verifying E1/W1 decoupling):
- `[CALIB TRANS V5 ConvA RV ]`: **`status=1`** (exact recovery)
- `[CALIB TRANS ALPH ConvB RV]`: **`status=1`** (exact recovery)

## Results (`440.8s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TRANS_V5_SAME` | 1,344 | 1,137 | 84.60% | 0 | 207 | 96.0s |
| `TRANS_V5_FLIP` | 1,344 | 1,133 | 84.30% | 0 | 211 | 49.9s |
| `TRANS_ALPH_SAME` | 1,344 | 911 | 67.78% | 0 | 433 | 48.0s |
| `TRANS_ALPH_FLIP` | 1,344 | 922 | 68.60% | 0 | 422 | 48.7s |
| `TRANS_EVEN_SAME` | 1,344 | 778 | 57.89% | 0 | 566 | 49.7s |
| `TRANS_EVEN_FLIP` | 1,344 | 784 | 58.33% | 0 | 560 | 50.0s |
| `TRANS_ETAO_SAME` | 1,344 | 934 | 69.49% | 0 | 410 | 48.7s |
| `TRANS_ETAO_FLIP` | 1,344 | 950 | 70.68% | 0 | 394 | 49.8s |
| **Total** | **10,752** | **7,549** | **70.21%** | **0** | **3,203** | **440.8s** |

## Scope & Caveats
- **`7,549/10,752 (70.21%)`** arbitrary-$P_0$ class-transition (`SAME` vs `FLIP`) rules are **exact `NO`**, **`0` `SAT`**.
- **`3,203` `CAP`** rules remain strictly **`UNKNOWN`** (not excluded).
- Unbracketed `d=0,3,8`, non-`TOP8` $B$, uncoupled `(s_same, s_flip)`, non-commuting transition steps, `OMIT_PREV`, and other letter partitions remain outside scope.
