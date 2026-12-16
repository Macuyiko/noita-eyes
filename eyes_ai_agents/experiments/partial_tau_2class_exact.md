# Experiment N2305 — Exact Arbitrary-$P_0$ Coupled Cluster-1+2 Search of Partial-Perturbation ($k = 3..42$) 2-Class Right-Action GAKs

- **Script:** [partial_tau_2class_exact.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/partial_tau_2class_exact.py)
- **Results JSON:** [partial_tau_2class_exact.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/partial_tau_2class_exact.json)
- **Corpus:** [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (`sha256: 7b5be43c9c92a25646f2b3a91a4dc2690432f8f824e7780f1875285a00a1510a`, zero-based header-inclusive coordinates).
- **Runtime:** `2,238.17s` across 24 cores (exact 128-bit bitmask-propagation DFS, zero heuristic approximation).

---

## Motivation & Scope

Directly motivated by `N2304 Thm 3` (the post-divergence `pos [10:35)` `d = 0` slow-decorrelation signal: `4.06x` on `[10:25)`, 50k MC `p = 0.00048`, `9/10` clade pairs -> `0.81x` on `[40:99)`, quantitatively matched by a common global clock `A` + partial-deck perturbation `tau` moving `k ~ 12..32` slots per trigger) and closing the exact small-support (`k = 3..25`) and arbitrary-offset (`off = 0..82`) blind spots left open by `N1250`, `N1263`, `N1764`, and `N1935`.

- **Model:** 2-class right-action GAK $D_{t+1} = D_t \circ A$ (ordinary slot $p \in [1, K-1]$) and $D_{t+1} = D_t \circ B$ (single trigger slot $p = 0$), with $A = \text{rot}(S)$, $B = A \circ \tau$, **arbitrary unknown initial deck $P_0 \in S_{83}$**, zero language assumption.
- **Partial-Perturbation Library (`29,506` deduplicated bijective $\tau \in S_{83}$ across 7 families, all 83 offsets `off = 0..82` unless noted):**
  - `POP_INS` (`6,474`): single-card move `pop(off), insert((off+d)%83)`, $|d| \in [2..40]$
  - `SUB_REV` (`3,320`): sub-deck reversal `reverse(off..off+k-1)`, $k \in [3..42]$
  - `SUB_ROT` (`6,974`): sub-deck rotation `sub_rot(off..off+k-1, r)`, $k \in [3..25], r \in [2..k-2]$
  - `BLOCK_SWAP` (`1,039`): adjacent block swap `m = 2..20`
  - `PART_FARO` (`1,743`): partial out/in riffle interleave, even $k \in [4..42]$
  - `K_SWAPS` (`3,320`): $m \in \{2,3,4,6,8,10,12,16\}$ disjoint adjacent/opposite/strided swaps
  - `CYCLES3` (`6,636`): **all** 3-cycles `(0, a, b)` containing trigger slot `0` (extending `N1935`'s 1-swap closure)
- **Exact Verifier Cascade:**
  - **Stage 1:** Strictly weak-tie-bounded coupled Cluster-1 (`W1[34:90]` + `E2[39:98]`, `f30, f35, f5` iterated conjugacy + singleton arc consistency).
  - **Stage 2:** Full Cluster-1 (`W1[33:96]` + `E2[39:106]`) + **alignment-free backward `W1[1:33]` replay** + independent Cluster-2 (`E4[68:101]` + `E5[33:66]`).
  - **Stage 3 (Follow-up on Stage-2 `SAT` hits):** Exact common-$P_0$ check across full `W1[1:103] + E1[33:37] + E4[1:21]`.

---

## Mandatory Planted Arbitrary-$P_0$ Controls (`12/12` PASS in `4.83s`)

All 12 end-to-end planted arbitrary-$P_0$ controls spanning all 5 alphabet sizes (`K = 27, 29, 32, 37, 41`), all 7 $\tau$ families, both `no_adj = True` and `no_adj = False`, AND backward `W1[1:33]` replay passed (`12/12`, `0` false exclusions).

---

## Target Sweep Results (`1,268,758` Exact Arbitrary-$P_0$ Rules)

| Config | $K$ | Strides $S$ | `no_adj` | Rules | Exact `NO` | Stage-2 `SAT` | `CAP` (`UNKNOWN`) | Runtime |
|---|---:|---|---|---:|---:|---:|---:|---:|
| `K27_NOADJ_T` | 27 | `27..41` (15) | `True` | `442,590` | `369,434` (`83.5%`) | **`0`** | `73,156` | `447.1s` |
| `K29_FINN_T` | 29 | `29..41` (13) | `True` | `383,578` | `290,313` (`75.7%`) | `2` -> **`0` Stage-3** | `93,263` | `622.7s` |
| `K32_PUNC_T` | 32 | `32..41` (10) | `True` | `295,060` | `152,905` (`51.8%`) | `28` (`0/25` Stage-3) | `142,127` | `957.2s` |
| `K41_CEIL_T` | 41 | `41` (1) | `True` | `29,506` | `1,449` (`4.9%`) | `309` (unverified) | `27,748` | `82.0s` |
| `K27_NOADJ_F` | 27 | `{27,31,37,41}` | `False` | `118,024` | `73,320` (`62.1%`) | **`0`** | `44,704` | `123.8s` |
| **Total** | | | | **`1,268,758`** | **`887,421` (`69.94%`)** | **`339` (`0` Stage-3 on `K27/29/32`)** | **`380,998`** | **`2,238.2s`** |

- Both `K27_NOADJ_T` (`442,590` rules) and `K27_NOADJ_F` (`118,024` rules) returned **`0` `SAT`** directly in Stage 1+2.
- All `2/2` `K29_FINN_T` (`SUB_REV` at `S=35, 36`) and all `25/25` saved `K32_PUNC_T` Stage-2 `SAT` candidates collapsed to **`0` (`0/27`)** under exact common-$P_0$ `W1[1:103] + E1[33:37] + E4[1:21]` verification.

---

## Caveats & Revisit Conditions

- **`380,998` `CAP` entries are strictly `UNKNOWN`, NOT exclusions** (especially concentrated at `S = 35, 36` and `K = 32, 41`).
- Stage-2 exclusions assume `max_wlen <= 12`, contiguous active alphabet `[0..K-1]` with single trigger slot `0`, post-step update, and exact Cluster-1/2 passage alignments (`W1[33:96]`, `E2[39:106]`, `E4[68:101]`, `E5[33:66]`).
- Non-contiguous / strided layouts (e.g., `A = rot(1)` with stride-2/3 active slots), PRE-STEP updates, multi-slot trigger classes (`|P_trig| >= 2`, e.g., vowels), non-cyclic `A`, `K41` Stage-3 verification, and `380,998` CAP rules remain open.
- Reproduce with `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/partial_tau_2class_exact.py`.
