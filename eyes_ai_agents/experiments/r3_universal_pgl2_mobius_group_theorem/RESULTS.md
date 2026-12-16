# Universal `PGL(2, p)` Möbius / Projective Linear Group Impossibility Theorem Across All Primes $p \in \{67, 71, 73, 79, 83\}$ (`1.07 x 10^23` 4-Tuples of `PGL(2, 83)`) (`N1762`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Cluster-1 Partial Bijections (`65` active cards in `1` connected component, `96` unique edges):** `H5` (`W1[29:57)~E2[34:62)`), `W1S` (`W1[33:66)~W1[63:96)`), `H1` (`E2[39:71)~E2[74:106)`), `H6` (`W1[60:87)~E2[70:97)`).

## Theorem (Model-Conditional on Exact Constant-Bijection Cluster-1 Maps)
For EVERY prime $p \in \{67, 71, 73, 79, 83\}$ (i.e. every prime projective line $\mathbb{P}^1(\mathbb{F}_p)$ of size $p+1 \in \{68, 72, 74, 80, 84\}$ large enough to embed the `65`-vertex Cluster-1 connected component, including `84`-point $\mathbb{P}^1(\mathbb{F}_{83})$ where one hidden/virtual point $\infty$ is added to the `83`-card deck!), there exists **ZERO** injective embedding $\iota : \{0..82\}_{\text{active}} \hookrightarrow \mathbb{P}^1(\mathbb{F}_p)$ such that `W1S + H6 + H5` (even WITHOUT `H1`!), `W1S + H6 + H1` (even WITHOUT `H5`!), or all 4 maps `H5 + W1S + H1 + H6` simultaneously conjugate into $\text{PGL}(2, p)$ (or its index-2 simple subgroup $\text{PSL}(2, p)$).

## Exact Lossless Sharp 3-Transitivity Reduction & Planted Calibrations
- **Cycle-1 Reduction (100% Lossless):** Inside Cycle 1 of `W1S + H6` (`23 -(W1S)-> 72 -(W1S)-> 73 -(W1S)-> 65`, `13 -(W1S)-> 21`, `13 -(H6)-> 23`, `21 -(H6)-> 65`), sharp 3-transitivity of $\text{PGL}(2, p)$ on $\mathbb{P}^1(\mathbb{F}_p)$ fixes $x(23)=0, x(72)=1, x(73)=\infty$ WLOG. Choosing $t = x(65) \in \mathbb{F}_p \setminus \{0,1\}$ (`p-2` choices) uniquely determines $g_{\text{W1S}}(x) = (tx - 1)/(x - 1)$. Choosing $u = x(13)$ (`p-3` choices) fixes $v = x(21) = g_{\text{W1S}}(u)$, pinning 2 values of $g_{\text{H6}}$ (`u -> 0`, `v -> t`) and leaving `p-1` choices for $g_{\text{H6}}$. Thus ALL $(p(p^2-1))^2$ pairs (e.g. `326,845,463,616` pairs for `PGL(2, 83)^2`) collapse losslessly to `(p-2)(p-3)(p-1)` triples (`531,360` for $p=83$)! For every surviving `(g_W1S, g_H6)` embedding of the `33`-vertex component, `3` internal edges of `H5` (`h5_in = 3`) and `4` internal edges of `H1` (`h1_in = 4`) uniquely determine $g_{\text{H5}}$ and $g_{\text{H1}}$ in $\text{PGL}(2, p)$, which are then propagated across all `65` vertices and `96` edges.
- **Planted Controls (4/4 PASS):**
  - `3/3` random arbitrary-$P_0$ $\text{PGL}(2, 83)^2$ plants on `W1S + H6` recovered the planted solution (`surv = 1, 13, 3388`).
  - `1/1` random arbitrary-$P_0$ 4-map $\text{PGL}(2, 83)^4$ plant across `H5 + W1S + H1 + H6` recovered the exact planted 4-tuple (`W1S+H6 surv = 5 -> full 4-map hits = 1`).

## Exhaustive Results (`7.84s` total across all 5 primes)

| Group | $|\text{PGL}(2, p)|$ | $|\mathbb{P}^1(\mathbb{F}_p)|$ | `W1S+H6` Surv | `+H5` (`NO H1`) | `+H1` (`NO H5`) | **Full 4-Map** | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PGL(2, 67)` | 300,696 | 68 | 40 | **0** | **0** | **0** | 0.91s |
| `PGL(2, 71)` | 357,840 | 72 | 50 | **0** | **0** | **0** | 1.28s |
| `PGL(2, 73)` | 388,944 | 74 | 84 | **0** | **0** | **0** | 1.54s |
| `PGL(2, 79)` | 492,960 | 80 | 139 | **0** | **0** | **0** | 2.05s |
| `PGL(2, 83)` | 571,704 | 84 | 203 | **0** | **0** | **0** | 2.06s |

*At $p=83$, the maximum number of matched edges across all `203` `W1S+H6` survivors in `PGL(2, 83)^4` (`1.07 x 10^23` 4-tuples) is `85/96` (every candidate has `>= 22` conflicts and `inj=False`).*

## Universal Consequence & Scope
- Regardless of alphabet size $K \in [2..83]$, class count (`2..83`), readout (`Plain`, `PRE-STEP`, `OMIT_PREV`, Multi-Bank, homophonic), prose formatting, initial deck $P_0$, headers, or stutters: **NO** right-action deck cipher whose transitions (including Möbius / fractional-linear / hidden-84th-card / `Cut-at-Used-Card` + Möbius) generate ANY subgroup of $\text{PGL}(2, p)$ for $p \in \{67, 71, 73, 79, 83\}$ can realize Cluster-1 (`W1S+H6+H5` or `W1S+H6+H1`).
- Explicitly model-conditional on exact constant-bijection Cluster-1 maps; prime-power fields $\text{PGL}(2, 64)$ / $\text{PGL}(2, 81)$, higher-rank projective groups, general $A_{83}/S_{83}$ actions, and non-deck ciphers remain outside this theorem's scope.
