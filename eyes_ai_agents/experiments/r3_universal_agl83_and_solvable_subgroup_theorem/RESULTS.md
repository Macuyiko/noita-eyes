# Universal `AGL(1, 83)` & Solvable Transitive Subgroup ($A_{83}$-or-$S_{83}$) Impossibility Theorem (`N1759`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Exact Cluster-1 Partial Bijections (4 windows, `96` unique directed edges across `65/83` active cards in `1` connected component):**
  - `H5`: `W1[29:57) -> E2[34:62)` (`28` pairs, `21` unique edges).
  - `W1S`: `W1[33:66) -> W1[63:96)` (`33` pairs, `27` unique edges).
  - `H1`: `E2[39:71) -> E2[74:106)` (`32` pairs, `26` unique edges).
  - `H6`: `W1[60:87) -> E2[70:97)` (`27` pairs, `22` unique edges).

## Theorem (Model-Conditional on Exact Constant-Bijection Cluster-1 Maps)
**Statement:** There exists **ZERO** initial deck permutation $P_0 \in S_{83}$ such that the Cluster-1 partial bijections simultaneously conjugate into the affine group $\text{AGL}(1, 83) = \{x \mapsto m x + b \pmod{83} : m \in \mathbb{F}_{83}^*, b \in \mathbb{F}_{83}\}$.
- By **Galois's Theorem (1832)** and the **Classification of Transitive Permutation Groups of Prime Degree $p$** (Burnside 1911; Feit 1980; Guralnick 1983; Dixon & Mortimer Theorem 4.1B): since $p = 83 = 2 \cdot 41 + 1$ is a safe prime not in $\{11, 23\}$ and not of the projective form $(q^d - 1)/(q - 1)$ for any prime power $q$ and $d \ge 2$, the **ONLY** transitive subgroups of $S_{83}$ are:
  1. Conjugates of subgroups of $\text{AGL}(1, 83)$ (all solvable transitive subgroups),
  2. $A_{83}$, and
  3. $S_{83}$.
- **Universal Consequence:** Conditional ONLY on exact constant-bijection `W1S + H6` (or independently `H5 + H1 + W1S`, or `H5 + H1 + H6`), **EVERY** right-action deck cipher on $83$ cards whose transition group $G = \langle U_0, U_1, \dots \rangle \le S_{83}$ is conjugate to ANY subgroup of $\text{AGL}(1, 83)$ is **universally impossible** — **regardless** of:
  - alphabet size $K \in [2..83]$,
  - number of shuffle classes (`2..83`-class, letter-dependent `Cut-at-Used-Card(a)` with any affine `B`, finite-state automata, word-length schedules, keystreams),
  - readout mechanism (Plain, `PRE-STEP`, `OMIT_PREV_PLAINTEXT`, Multi-Bank, arbitrary subset $H \subset \mathbb{Z}_{83}$, homophonic),
  - prose formatting (double/triple spaces, unbounded word lengths, punctuation, language),
  - initial deck $P_0 \in S_{83}$, headers, or stutters.
- **Corollary (`A_83`-or-`S_83` Requirement):** Every transitive transition group $G \le S_{83}$ compatible with Cluster-1 — including EVERY cipher containing an $83$-cycle (any cyclic rotation $R^s$ or `Cut-at-Used-Card(a)`) — **MUST** satisfy $G = A_{83}$ or $G = S_{83}$ (strictly non-affine and non-solvable).
- **Immediate Concrete Closures:**
  - Universally closes `Cut-at-Used-Card(a)` for **ALL** `a in [0..82]` paired with **ALL `6,806` affine `B in AGL(1, 83)`** (including **`17/43` `CAT43`** shuffles: `FARO_OUT`, `FARO_OUT_INV`, `REV`, `REV_BOTH_HALF`, `REV_42_41`, `REV_ROT1`, `PILES_2_REV`, `PILES_3/4/6/7_FWD`, `PILES_3/4/6/7_INV`, `MUL_5`, `MUL_11`; and **`43/237` `NONCAT237`** shuffles!) with ZERO stutter, header, formatting, or `K` assumptions.
  - Universally closes ALL `113` `N1756` `OMIT_AGL83` CAPs and ALL `K = 2..83` `AGL(1, 83)` ciphers of arbitrary class count.

## Exhaustive Proof, Cross-Check, & Calibration
- **Sharp 2-Transitivity Reduction:** Fixing any non-fixed edge $r_0 \to r_1$ of map $A$ to $x(r_0) = 0, x(r_1) = 1$ (lossless by sharp 2-transitivity of $\text{AGL}(1, 83)$) fixes $b_0 = 1$, leaving exactly $82 \times 82 \times 83 = 558,092$ canonical triples $(m_0, m_1, b_1)$ covering all $6,806^2 = 46,321,636$ ordered pairs in $\text{AGL}(1, 83)^2$.
- **Planted Controls (5/5 PASS):** `5` random arbitrary-$P_0$ $\text{AGL}(1, 83)^2$ keys sampled on the exact domains of `W1S` and `H6` all recovered the exact planted `(mA, mB)` (`true_recovered=True` on `5/5`).
- **Two Independent Exact Refutations + Independent Brute-Force Cross-Check:**
  1. **`W1S + H6` ALONE (`NO H5, NO H1`):** `33`-vertex connected component (`34` edges, `2` independent cycles: 6-cycle `21->(W1S-)13->(H6+)23->(W1S+)72->(W1S+)73->(W1S+)65->(H6-)21` and 12-cycle `64->(W1S+)62->(H6+)26->(W1S+)67->(W1S+)37->(H6-)6->(W1S+)44->(W1S+)46->(H6+)72->(W1S-)23->(H6-)13->(W1S+)21->(W1S+)64`): **`0` survivors** in $\text{AGL}(1, 83)^2$ — independently brute-force verified across all `558,092` `(m0, m1, b1)` triples (`0` hits in `2.59s`).
  2. **`H5 + H1 + W1S` ALONE (`NO H6`):** `H5 + H1` narrows all `46.3M` pairs to `58` survivors (`36`-vertex component); intersecting with the `5` internal `W1S` edges yields **`0` survivors** in $\text{AGL}(1, 83)^3$.
  3. **`H5 + H1 + H6` ALONE (`NO W1S`):** Intersecting the `58` `H5 + H1` survivors with `H6` yields **`0` survivors** in $\text{AGL}(1, 83)^3$.
- **All-4 Leave-One-Window-Out & All-96 Leave-One-Edge-Out Robustness:**
  - Dropping **ANY** one of the four windows `{H5, W1S, H1, H6}` STILL yields **`0` survivors** (`4/4` triples = `0`).
  - Dropping **ANY** single one of the `96` directed edges across `H5 + W1S + H1 + H6` STILL yields **`0` survivors** (`96/96 = 100.00%`; even within `W1S + H6` alone, `37/49` single-edge deletions remain `0`).
- **Intransitive Prime-Degree Affine Subgroups $\text{AGL}(1, p)$ (`12` primes $p \in \{37..83\}$):**
  - Across ALL `12` primes $p \in \{37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83\}$, `H5 + H1 + W1S` yields **`0` survivors** (`12/12 = 100%` excluded; `W1S + H6` alone yields `0` on `11/12` primes and `4` on $p=73$).

## Scope & Honest Limitations
- Explicitly **model-conditional** on the full Cluster-1 windows (or any 3 of `{H5, W1S, H1, H6}`, or `W1S + H6` alone) being exact constant bijections.
- **Trimmed-Core Caveat:** When all four windows are simultaneously trimmed to their strict repeat-supported interior spans (`H5[1:23], W1S[1:27], H1[0:24], H6[4:22]`), every *pairwise* trimmed graph becomes acyclic (0 cycles), while the 4-map trimmed union still forms a `33`-vertex component with `10` cycles (untested in $\text{AGL}(1, 83)^4$ here). Cluster-2 `H3 + M_late` alone (`17`-vertex component) admits `2,806` $\text{AGL}(1, 83)^2$ solutions.
- Non-affine right-action deck ciphers generating $A_{83}$ or $S_{83}$, left-action / non-bijective / stateful-readout ciphers, and non-deck ciphers remain outside this theorem's scope.
