# N2310 — Universal Generalized Chaocipher Obstruction (All $(83!)^2 + (82!)^2$) & Exact Same-Offset Support Lower Bound $|\text{supp}(\delta_{E4/E5})| \ge 6$

## Summary

Purely exact, solver-free algebraic proofs on `data/corpus.json` (`sha256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive `[start:end)`), with zero heuristic search, zero alphabet size cap ($K \le 83$ / $K \le 82$), and zero language/layout assumptions (`0.073s`).

## Theorem 1 — Universal Generalized Injective-Step Chaocipher Obstruction

Consider **any** Raw-83 right-action cipher of the form
$$D_{t+1} = D_t \circ N_1 \circ C^{\text{step}(p_t)} \circ N_2$$
or **any** 82+1 hidden-card cipher
$$D_{t+1} = (D_t \circ \text{swap}(p_t, 82)) \circ N_1 \circ C^{\text{step}(p_t)} \circ N_2$$
where $C \in S_M$ is *any* fixed $M$-cycle (conjugate to $\text{rot}(1)$), $N_1, N_2 \in S_M$ are *any* two arbitrary nonlinear permutations (covering all $(83!)^2 = 1.56 \times 10^{249}$ Raw-83 and $(82!)^2 = 2.26 \times 10^{245}$ H82 pairs, including all Byrne Chaociphers $R^{p+S} \circ N$, reverse-order $N \circ R^{p+S}$, affine-step $R^{ap+b} \circ N$, and arbitrary injective step tables $\text{step}: P \to \mathbb{Z}_M$).

- **Primary Witness (`E4/E5[27:32]`):** `E4[27:32] = [76, 4, 34, 60, 63]` vs `E5[27:32] = [76, 59, 34, 60, 63]` (`p = 83^{-3} = 1.75 \times 10^{-6}` for the 3-cell literal re-sync `[34, 60, 63]`).
  - Under synchronized literal re-sync (`D_{E4}(28) = D_{E5}(28) = D`, $p_{28} \neq p'_{28}$, equal $q_{29}$ emitting `34 != 76 = E4[27]`), `34` occupies a unique non-hidden slot $x^* \notin \{p_{28}, p'_{28}\}$ in $D$, forcing:
    $$(N_1 \circ C^{\text{step}(p_{28})} \circ N_2)[q_{29}] = x^* = (N_1 \circ C^{\text{step}(p'_{28})} \circ N_2)[q_{29}] \implies \text{step}(p_{28}) \equiv \text{step}(p'_{28}) \pmod M.$$
  - Thus **no injective step function $\text{step}: P \to \mathbb{Z}_M$ can exist** for any $N_1, N_2 \in S_M$ or any $K \le M$.
- **Independent Secondary & Tertiary Witnesses:** `E4/E5[40:43]` (`[55, 19, 62]` vs `[55, 52, 62]`, `62 != 55`) and `W4/E5[20:23]` (`[47, 60, 21]` vs `[47, 33, 21]`, `21 != 47`).
- **Planted Controls:** `0/500` Raw-83 and `0/500` H82 random `(N_1, N_2, P_0, injective step)` instances permit non-hidden resync, while `100/100` non-injective 2-class controls (`step(p) == step(p')`) re-sync identically.

## Theorem 2 — Exact Same-Offset Transition Support Lower Bound $|\text{supp}(\delta_{E4/E5})| \ge 6$

- `E4[46:66] <-> E5[47:67]` (`m_pre`: `L = 20`, `16` pairs, `4` repeats; triple-confirmed by `W4[48:67]` `16/16`) and `E4[68:98] <-> E5[69:99]` (`m_post`: `L = 30`, `25` pairs, `5` repeats; triple-confirmed by `W4[71:101]` `25/25`) maintain the **exact same offset `d = +1`** across the 2-cell boundary `E4[66:68] = [78, 26]` vs `E5[67:69] = [75, 54]`.
- Under any right-action GAK, $\delta_{E4} = m_{\text{post}}^{-1} \circ m_{\text{pre}}$ is conjugate to $V U^{-1}$ (where $U, V$ are the 2-step update words of `E4[66:68]` and `E5[67:69]`):
  - **Exact fixed point:** `69 -> 69` (equivalently `31 -> 31` in $\delta_{E5}$).
  - **Proven distinct moved symbols (`>= 6`):** `{38, 51, 62, 67, 75, 79}` in `E4` (`38 -> 62`, `51 -> 67`, plus `75, 79` disagreeing between `m_pre` and `m_post`), equivalently `{8, 9, 19, 22, 42, 48}` in `E5` (`4/5` tested overlapping points moved!).
- **Deterministic & Statistical Consequences:**
  - **100% deterministic exclusion** of any 1-char substitution under *every* 1-swap-per-step cipher $G(p) = \text{swap}(f_1(p), f_2(p)) \circ R^S$ (all $83^{83} \cdot 83$ partner functions, including all mirror/linear/nonlinear partner swaps: $V U^{-1} = \sigma' \sigma$ moves at most `4 < 6` cards; verified `max_supp_1char = 4` across 500 random trials) and any 1-trigger diff under $k \le 5$ partial perturbations $\tau$.
  - Even for a 2-char diff under any 1-swap-per-step cipher ($V U^{-1} = \sigma'_1 \tilde{\sigma}'_2 \tilde{\sigma}_2 \sigma_1$, verified `max_supp_2char = 8`), exact hypergeometric $P(\ge 4/5 \text{ moved} \mid k \le 8) = \mathbf{1.83 \times 10^{-4}}$ (`0.00124` for H82 $k \le 12$).

## Theorem 3 — Cluster-1 & 4-Way `E3/E4/E5/W4` Algebraic Closure

- `E1/W1` triangle on literal `E1[37:50] == W1[37:50]`: $d_2 \circ f_{28} = f_{30}$ holds **`10/10`**.
- `W1/E2` rectangle: $f_{10} \circ f_{30} = f_{35} \circ f_5$ holds **`18/18`**.
- 4-way `E3[63:91] <-> E4[72:100] <-> E5[73:101] <-> W4[75:103]`: $f_1 \circ m_{34} = m_{35}$ (`23/24`), $f_3 \circ m_{34} = m_{3w}$ (**`25/25`**), and $m_{34}$ does not commute with $f_3$ (`0/3`).

## Scope & Conditional Boundaries

Theorems 1–2 are exact algebraic proofs conditional on synchronized equal-plaintext alignment of the stated literal re-sync (`E4/E5[27:32]`) and isomorph (`E4[46:66]` + `E4[68:98]`) windows. Theorem 1 leaves non-injective step functions (e.g., $C$-class GAKs where multiple letters share the same step) open; Theorem 2 leaves large-support ($k \ge 6$) perturbations open.
