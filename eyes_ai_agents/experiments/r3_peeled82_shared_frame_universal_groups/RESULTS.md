# Shared-Frame Peeled-82 Universal Algebraic Obstruction (`N2253`)

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Two-layer separated-responsibility cipher where Layer 2 is the unique non-trivial $S_{82}$-equivariant stateful no-double outer deck `swap(outer[y], outer[82])` (`N2252`) with a **shared** initial outer deck $\text{outer}_0 \in S_{83}$ (shared initial hidden card $h_0 \in \{0..82\} \setminus \{66\}$) across `W1[1:]` and `E2[1:]`, and Layer 1 is any arbitrary mechanism whose peeled-82 Cluster-1 `[1:]` transitions factor through a non-trivial transitive quotient homomorphism $\phi: V(\text{Peeled-C1}) \to \{0..m-1\}$ into a group $G \le S_m$.
- **Exact $h_0$-Invariance Theorem:** Because `W1[1] == E2[1] == 66`, emitting raw index `1` places `66` into the hidden slot `deck[82]` in **both** `W1` and `E2` simultaneously. Changing $h_0 \in \{0..82\} \setminus \{66\}$ (or any $\text{outer}_0 \in S_{83}$) merely conjugates the remaining 82 slots identically in both panels. Direct graph-isomorphism verification confirms all `82 / 82` valid shared $h_0$ yield **1 unique isomorphism class** of peeled-82 Cluster-1 `[1:]` quotient graph.
- **Peeled-82 Cluster-1 `[1:]` Bijections** (`pfW = peel_full(W1, h0)`, `pfE = peel_full(E2, h0)` on `body[1:]`, best ordering `[0, 2, 3, 1]` with `n_m2 = 2, n_m3 = 22`):
  - `H5[1:]`: `pfW[29:56)` <-> `pfE[34:61)` (`27` pairs)
  - `W1S[1:]`: `pfW[33:65)` <-> `pfW[63:95)` (`32` pairs)
  - `H1[1:]`: `pfE[39:70)` <-> `pfE[74:105)` (`31` pairs)
  - `H6[1:]`: `pfW[60:86)` <-> `pfE[70:96)` (`26` pairs)

## Mandatory Planted Calibration (`1/1 PASS`)
| Test | Degree | $|G|$ | Reps | `S1` | `S2` | `S3_TRANS` | Runtime | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CALIB1_P82_AGL1_41` | 41 | 1,640 | 41 | 80 | 40 | **40** | `8.80s` | **PASS** |

## Exhaustive Primitive-Group Quotient Results (`0 / 33` Groups, `0 / 82` Shared $h_0$)
| Family / Group | Degree $m$ | $|G|$ | Conj Reps | `S1` | `S2` | `S3_TRANS` | Runtime |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`AGL(1, 41)` x ALL `82/82` $h_0 \neq 66$** | 41 | 1,640 | 41 | 67,239 each | **0** each | **0 / 82** | `139.0s` |
| **`AGL(1, p)` (ALL 21 primes $p = 5..83$)** | 5..83 | 20..6,806 | 5..83 | 99..564,897 | **0** all 21 | **0 / 21** | `205.7s` |
| `S_3` | 3 | 6 | 3 | 17 | 0 | **0** | `0.06s` |
| `S_4` | 4 | 24 | 5 | 119 | 0 | **0** | `0.05s` |
| `S_5` | 5 | 120 | 7 | 839 | 0 | **0** | `0.07s` |
| `S_6` | 6 | 720 | 11 | 7,919 | 58 | **0** | `0.16s` |
| `S_7` | 7 | 5,040 | 15 | 75,599 | 2,003 | **0** | `6.11s` |
| `PSL(2, 7)` | 8 | 168 | 6 | 1,007 | 0 | **0** | `0.08s` |
| `PSL(2, 11)` | 12 | 660 | 8 | 5,279 | 0 | **0** | `0.16s` |
| `PSL(2, 13)` | 14 | 1,092 | 9 | 9,827 | 0 | **0** | `0.24s` |
| `PSL(2, 17)` | 18 | 2,448 | 11 | 26,927 | 0 | **0** | `1.05s` |
| `PSL(2, 19)` | 20 | 3,420 | 12 | 41,039 | 0 | **0** | `2.22s` |
| `AGL(3, 2)` | 8 | 1,344 | 11 | 14,783 | 109 | **0** | `0.40s` |
| **`M_12`** | 12 | 95,040 | 15 | 1,425,599 | 49,283 | **0** | `1,974.19s` |

- **Grand Total (`2,349.2s`):** **`0 / 33` primitive groups** (plus direct `0 / 82` shared-$h_0$ check on `AGL(1, 41)`, exact prime divisor of $82 = 2 \times 41$) admit ANY non-trivial transitive quotient homomorphism on the shared-frame peeled-82 Cluster-1 `[1:]` graph across all $83!$ shared initial outer decks $\text{outer}_0 \in S_{83}$.

## Revisit Conditions & Boundaries
- Conditional on shared initial outer deck $\text{outer}_0 \in S_{83}$ across `W1[1:]` and `E2[1:]`, exact Layer-2 `swap(outer[y], outer[82])`, and exact shifted Cluster-1 `[1:]` bijections (`H5[1:], W1S[1:], H1[1:], H6[1:]`).
- Independent outer decks $(\text{outer}_{W1,0}, \text{outer}_{E2,0}) \in S_{83}^2$ without shared frame, non-`swap(y, 82)` outer layers (e.g., $C_{82}$-equivariant outer decks), and larger primitive quotient groups ($S_8+$, $AGL(4,2)$, $M_{22..24}$) on peeled-82 remain separate scopes.
