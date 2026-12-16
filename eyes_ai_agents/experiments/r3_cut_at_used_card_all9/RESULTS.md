# First-Ever `Cut-at-Used-Card` / Autokey-Shift Deck Cipher (`U_let(p) = R^{(a+p) mod 83}` + Space `B`, `N1605`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Plaintext-value-indexed cyclic deck cipher ("Cut-at-Used-Card", 0% previously tested in `ledger.csv`), arbitrary unknown `P_0 in S_83`, `K=27` (`Space=0`, letters `1..26`), `no_adj=True`, `max_wlen=12`, **ZERO header assumptions** (body starts at pos `1` of each panel):
  - **Letter (`p in 1..26`)**: emit `c = P[p]`; `P_{t+1} = P_t o R^{(a + p) mod 83}` (`a in [1..56]`, moving emitted card `c` deterministically to slot `(-a) mod 83 in [27..82]`; e.g., `a=1` is the canonical physical cut `P = P[p+1:] + P[:p+1]`).
  - **Space (`p == 0`)**: `SP_ONLY_B` (`P_{t+1} = P_t o B`) and `SP_CUT_THEN_B` (`P_{t+1} = P_t o R^a o B`).
  - **Generative Fingerprint Check**: Matches `lag1 = 0.00x`, `lag2 ~ 0.45x` (at `a=41`), `lag3 ~ 1.19x`, `lag4 ~ 1.19x`, `IC ~ 0.0121`, and ALL `13` constant-bijection corpus isomorphs automatically (right action!).
  - **Exact Two-Stage Solver**: Stage-A sequential 9-panel (`E4..E1`) 1-card 83-bit slot-mask propagation + singleton-collision pruning (ZERO isomorph assumptions, `cap=300k`) + Stage-B `W1S` (`W1[33:57) ~ W1[63:87)`) exact `z`-sync + `19`-card bijection slot intersection (`cap=500k`).
  - *Important caveat*: Because `Cut-at-Used-Card` fans out up to `26` bits per unknown letter step under 1-card relaxation, all `12,596` `SAT` results below are **coarse 1-card space-bit relaxation survivors (`UNKNOWN`, NOT full-`p_t` witnesses)**; the `4,221` `NO` results are **100% mathematically sound exact exclusions** (primarily at low offsets `a=1..14` where lag-2/lag-3 repeat trajectories forbid return to `[0..26]`).

## Mandatory Planted Calibrations (`4/4` PASS)
1. `CALIB1 CUTAT ONLYB a=1 FO`: `status=1` (all `9` panels).
2. `CALIB2 CUTAT CUTTHENB a=1 M0`: `status=1` (all `9` panels).
3. `CALIB3 CUTAT ONLYB a=10 RV`: `status=1` (all `9` panels).
4. `CALIB4 CUTAT W1S a=1 FO`: `status=1` (`W1S` 19-card bijection exact).

## Results (`177.9s` total)

| Group | Rules | Exact `NO` | Rate | Coarse 1-Card `SAT` (`UNKNOWN`) | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `CUTAT_ONLYB_CAT43_A1_56` | `2,408` | `402` | `16.69%` | `2,006` | `0` | `25.0s` |
| `CUTAT_CUTTHENB_CAT43_A1_28` | `1,204` | `226` | `18.77%` | `977` | `1` | `17.7s` |
| `CUTAT_ONLYB_NC237_A1_14` | `3,318` | `1,048` | `31.59%` | `2,267` | `3` | `54.3s` |
| `CUTAT_ONLYB_PRNG10_A1_2` | `6,594` | `1,722` | `26.11%` | `4,872` | `0` | `54.5s` |
| `CUTAT_CUTTHENB_PRNG10_A1` | `3,297` | `823` | `24.96%` | `2,474` | `0` | `24.5s` |
| **Grand Total** | **`16,821`** | **`4,221`** | **`25.0936%`** | **`12,596`** | **`4`** | **`177.9s`** |

## Scope & Revisit Conditions
- `12,596` coarse 1-card relaxation survivors and `4` `CAP` rules remain strictly `UNKNOWN` (not excluded and not verified decryption witnesses).
- Reopen with a joint multi-card / word-sum-rotation `R^{S_word}` Cluster-1 (`H5+W1S+H1+H6`) or SAT solver capable of resolving `a >= 11` (especially `a ~ 41`) without 1-card fan-out loss, or `K != 27` / arbitrary unstructured `B in S_83`.
