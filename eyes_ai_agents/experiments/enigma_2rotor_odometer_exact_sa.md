# N2301: Exact Deductive & 11.616B-Eval Calibrated SA Investigation of Nonlinear Two-Rotor Enigma Odometer / 2-Block Piecewise-Rotating Ciphers on Both Peeled 82+1 and Raw-83

## 1. Objective & Scope

This experiment investigates **Direction (3)** — non-abelian / nonlinear composed two-rotor Enigma-style odometer ciphers (and, strictly more generally, arbitrary 2-block re-keyed rotating substitution ciphers):
$$y_i = R_2\big((R_1[(p_i + i \cdot S_1) \bmod M] + b_i \cdot S_2) \bmod M\big), \qquad R_1, R_2 \in S_M,$$
where $b_i \in \{0, 1\}$ (single-notch turnover at position $t_{\text{notch}}$) or $b_i = \lfloor (i + \phi) / N \rfloor$ (periodic multi-notch turnover), on **both** Peeled `82+1` hidden-card decks ($M = 82$, `1,018` tokens `raw[2, end)`) and Raw-83 decks ($M = 83$, `1,027` body cells `raw[1, end)`), using **strictly `data/corpus.json` and the 60 repeat-supported weak ties ONLY** (no language/layout/class-size assumptions, keeping $K = 26, 41, 58+$ live).

Because any two-rotor Enigma odometer with a single turnover at $t_{\text{notch}}$ reduces to two fixed bijections $X_0, X_1 \in S_M$ (`p_i = (X_{b_i}[sym_i] - i*S_1) % M`), both Parts 1 and 2 simultaneously test the strictly broader class of **arbitrary unrelated 2-block re-keyed rotating bijections** $(X_0, X_1) \in S_M \times S_M$.

## 2. Part 1: Exact Dual-Certified Within-Block Deductive Exclusions (Any $K \le 82/83$, 3.37s)

Without knowing $R_1$, $R_2$, or $S_2$, restricting the 60 weak ties to ties whose both endpoints lie in the same odometer block yields an exact linear system over $\mathbb{F}_{83}$ (Raw-83) or $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$ (`FIB3` + `CRT_PARITY` for Peeled `82+1`).

- **Controls:** `8 / 8` planted compatibility controls across both single-notch and multi-notch configurations on Raw-83 and Peeled `82+1` passed with **0 false exclusions**.
- **Single-notch (`t_notch = 2..135`, 134 positions; `188 / 188` explicit dual certificates verified, 0 failures):**
  - **Peeled `82+1`:** **`109 / 134` (`81.3%`)** formally excluded, leaving ONLY `25` surviving split positions `t_notch in 69..93` (50 canonical `(t_notch, S1 in {1, 2})` orbits via $\mathbb{Z}_{82}^*$ scaling).
  - **Raw-83:** **`79 / 134` (`59.0%`)** formally excluded, leaving ONLY `55` surviving split positions `t_notch in 39..93` (55 canonical `(t_notch, S1 = 1)` orbits via $\mathbb{Z}_{83}^*$ scaling).
- **Periodic multi-notch (`N = 2..135`, `phi = 0..N-1`, `9,179` pairs):**
  - **Peeled `82+1`:** **`6,105 / 9,179` (`66.5%`)** excluded (`0` periods excluded for all `phi`).
  - **Raw-83:** **`3,240 / 9,179` (`35.3%`)** excluded (`0` periods excluded for all `phi`).

## 3. Part 2: Complete 105-Orbit Calibrated SA Scan Under Both Zipfian-IC & Entropy-MLE (11.616B Target Evals)

Every surviving single-notch orbit (`50` Peeled-82 + `55` Raw-83 = `105` orbits) was scanned under **both** Zipfian-IC and Shannon-Entropy MLE (`210` runs at `24 x 2M = 48M` evals/orbit = `10.080B` scan evals), followed by deep `48 x 4M = 192M` passes on the top 2 orbits of each of the 4 blocks (`8 x 192M = 1.536B` deep evals; **`11.616B` target evals total**, `4,885.8s`). Every reported endpoint was independently re-evaluated and bijection-asserted.

### Matched Controls (`24 x 2M = 48M` evals each, identical to scan budget)

| Control | True E | Best E | `bt` | `K` | `sq` | `bt = 0` Hits |
|---|---:|---:|---:|---:|---:|---:|
| `IC_H82_K26_N82_S1` | `-2,673.6` | **`-2,794.18`** | `0` | `42` | `129,872` | `21/24` |
| `IC_H82_K41_N82_S1` | `-1,839.9` | **`-1,904.74`** | `2` | `52` | `90,852` | `0/24` |
| `IC_H82_K41_N75_S2` | `-1,787.6` | **`-1,883.58`** | `7` | `63` | `92,458` | `0/24` |
| `IC_H82_K58_N82_S1` | `-1,777.5` | **`-1,862.20`** | `0` | `69` | `89,350` | `3/24` |
| `IC_H82_NULL_N82` | — | `-658.88` | `16` | `82` | `41,358` | `0/24` |
| `IC_R83_K41_N83_S1` | `-1,932.1` | **`-2,015.81`** | `8` | `67` | `99,105` | `0/24` |
| `IC_R83_K58_N60_S1` | `-1,884.5` | **`-1,950.51`** | `6` | `65` | `95,273` | `0/24` |
| `IC_R83_NULL_N83` | — | `-680.61` | `19` | `83` | `43,505` | `0/24` |
| `MLE_H82_UNIF26` | `-7,440.7` | **`-7,453.82`** | `0` | `26` | `41,402` | `9/24` |
| `MLE_H82_FLAT41` | `-7,177.9` | **`-7,196.10`** | `0` | `41` | `52,026` | `11/24` |
| `MLE_H82_NULL` | — | `-6,116.03` | `31` | `65` | `32,670` | `0/24` |
| `MLE_R83_UNIF26` | `-7,548.0` | **`-7,560.19`** | `0` | `26` | `42,983` | `22/24` |
| `MLE_R83_NULL` | — | `-5,980.69` | `37` | `64` | `29,511` | `0/24` |

### Target Results (`105` Surviving Orbits x `{IC, MLE}` + `8` Deep Passes)

| Suite | Orbits | Scan Best E | Scan Median E | Deep Pass Best E (`48 x 4M`) | Gap vs Matched Controls |
|---|---:|---:|---:|---:|---|
| `IC_H82` | `50` | `-1,061.42` (`tn=69, S1=1, bt=25, K=82`) | `-811.17` | `-1,074.48` (`tn=69, bt=24, K=82, sq=63158`) | **`> 787` worse** than `K=26..58` controls (`-2,794..-1,862`) |
| `IC_R83` | `55` | `-1,226.10` (`tn=58, S1=1, bt=0, K=83, sq=61391`) | `-1,156.76` | `-1,229.43` (`tn=58, bt=3, K=83`); `-1,227.88` (`tn=69, min_bt=0, K=83, sq=66199`) | **`> 721` worse** than `K=41..58` controls (`-2,016..-1,951`) |
| `MLE_H82` | `50` | `-6,219.90` (`tn=69, S1=1, bt=29, K=65`) | `-6,119.69` | `-6,231.48` (`tn=69, bt=22, K=69, sq=39698`) | **`> 964` worse** than `FLAT41` (`-7,196`) & **`> 1,222` worse** than `UNIF26` (`-7,454`) |
| `MLE_R83` | `55` | `-6,408.67` (`tn=65, S1=1, bt=2, K=66`) | `-6,305.07` | `-6,397.26` (`tn=65, bt=14, K=63`); `-6,385.28` (`tn=66, bt=4, K=68`) | **`> 1,151` worse** than `UNIF26` (`-7,560`) |

*(Note: on `IC_R83`, 166 free bijection slots admit `bt = 0` overfitting witnesses at `K = 83, sq = 61k..66k`, still >721 energy units and >29k `sq` worse than planted `K = 41..58` controls.)*

## 4. Boundaries & Remaining Open Scope

- **Part 1 exclusions** (`109/134` Peeled-82 and `79/134` Raw-83 single-notch; `6,105/9,179` Peeled-82 and `3,240/9,179` Raw-83 multi-notch) are **formal deductive proofs** valid for any $K \le 82/83$ and any secret nonlinear rotors $(R_1, R_2)$.
- **Part 2 scans** (`11.616B` evals across all `105` surviving single-notch orbits under IC and MLE) are **calibrated heuristic recovery scans**, NOT formal deductive exclusions.
- **Remains open:** Multi-notch (`>= 3` blocks per panel) Enigma odometers at surviving `(N, phi)` pairs, per-panel independent notch offsets, ultra-flat high-entropy plaintexts (`K > 58` flat), and formal deductive proofs for the surviving single-notch splits.

## 5. Reproducibility

- Script: `experiments/enigma_2rotor_odometer_exact_sa.py` (`SHA-256: c4f77de057bb1d4e5b2b9a043e4c5e0000c3eba56de6927532398e637168a1d1`)
- Output JSON: `experiments/enigma_2rotor_odometer_exact_sa.json` *(note: internal metadata tag reads `N2299` from pre-run drafting; assigned ledger ID is `N2301`)*
- Corpus: `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`)
- Command: `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/enigma_2rotor_odometer_exact_sa.py`
