# Experiment N2303 — Calibrated 10.71B-Eval SA Scan of Symmetric Neighbor-Exchange Deck Ciphers (`swap(p-D, p+D) + rot(S)`)

- **Script:** [sym_neighbor_swap_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/sym_neighbor_swap_sa_scan.py)
- **Results JSON:** [sym_neighbor_swap_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/sym_neighbor_swap_sa_scan.json)
- **Corpus:** [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (`sha256: 7b5be43c9c92a25646f2b3a91a4dc2690432f8f824e7780f1875285a00a1510a`, 9 panels, zero-based header-inclusive coordinates).
- **Runtime & Budget:** `4,889.46s`, **`10,713,600,000` target evaluations** across `126` canonical `(D, S)` orbits (`42` Raw-83 + `84` Peeled-82) x `{TRIG, UNCOND}` (`252` scan orbits at `24 x 1.2M = 28.8M` evals each + `24` deep passes at `48 x 3M = 144M` evals each across `{IC, MLE}`).

---

## Model & Equivariance

Symmetric neighbor-exchange deck update (`swap(deck[(p - D) % M], deck[(p + D) % M])` followed by `rot(S)`), tested in both unconditional (`UNCOND`: every input swaps) and per-input triggered (`TRIG`: binary trigger bit `trig[p] in {0, 1}`) modes on Raw-83 (`M = 83`, `42` canonical orbits) and Peeled-82 (`M = 82`, `84` canonical orbits, common Layer-2 hidden-card reset).

## Mandatory Calibrated Controls (`13` Controls, Identical `24 x 1.2M` Budget)

| Control | True E | Best E | Best `bt` | `bt=0` hits | Status |
|---|---:|---:|---:|---:|---|
| `R83_TRIG_K41_IC` | `-1964.1` | `-1966.2` | `0` | `3/24` | Exact recovery |
| `R83_TRIG_K58_IC` | `-1245.7` | `-988.1` | `20` | `0/24` | Incomplete (`K=58`) |
| `R83_TRIG_FLAT41_MLE` | `-7992.6` | `-7992.6` | `0` | `13/24` | Exact recovery |
| `R83_UNCOND_K41_IC` | `-1728.0` | `-552.8` | `30` | `0/24` | Weak (`UNCOND K=41`) |
| `R83_UNCOND_K58_IC` | `-1700.4` | `-1700.4` | `0` | `1/24` | Exact recovery |
| `H82_TRIG_K41_IC` | `-1674.1` | `-1681.5` | `0` | `4/24` | Exact recovery |
| `H82_TRIG_K58_IC` | `-1412.8` | `-1412.8` | `0` | `2/24` | Exact recovery |
| `H82_TRIG_UNIF26_MLE` | `-8235.3` | `-8235.3` | `0` | `16/24` | Exact recovery |
| `H82_UNCOND_K41_IC` | `-1670.0` | `-420.4` | `45` | `0/24` | Weak (`UNCOND K=41`) |
| `H82_UNCOND_S0_K41_IC` | `-2045.3` | `-1169.1` | `11` | `0/24` | Incomplete (`S=0`) |
| `NULL_R83_TRIG_IC` | `-1741.8` | `-1108.0` | `23` | `0/24` | Null baseline |
| `NULL_H82_UNCOND_IC` | `-1696.7` | `-202.1` | `47` | `0/24` | Null baseline |
| `NULL_H82_TRIG_MLE` | `-8249.0` | `-7717.4` | `15` | `0/24` | Null baseline |

## Target Results (`0` Genuine Hits Across All 252 Orbits + 24 Deep Passes)

| Block | Orbits | Scan Best IC `E` | Deep Best IC `E` | Deep Best MLE `E` | Deep `bt=0` |
|---|---:|---:|---:|---:|---:|
| `R83_TRIG` | 42 | `-818.02` (`D=10,S=1`) | `-870.06` (`K=83`) | `-6584.89` (`K=79`) | `0/144` |
| `R83_UNCOND` | 42 | `-600.09` (`D=25,S=1`) | `-629.01` (`K=83`) | `-6341.66` (`K=81`) | `0/144` |
| `H82_TRIG` | 84 | `-728.82` (`D=10,S=1`) | `-753.32` (`K=82`) | `-6424.09` (`K=76`) | `0/144` |
| `H82_UNCOND` | 84 | `-514.52` (`D=28,S=1`) | `-567.64` (`K=82`) | `-6250.22` (`K=80`) | `0/144` |

The 3 single-restart `bt=0` scan witnesses (`R83_TRIG D=17`, `R83_UNCOND D=16, 17`) are `K=83` overfitting states (`E = -725..-537`, worse than even the `NULL_R83_TRIG` baseline `-1108.0`). All deep IC energies (`-870..-568`) and deep MLE energies (`-6585..-6182`) remain far worse than calibrated `TRIG` controls (`IC: -1966..-1413`, `MLE: -8235..-7993`).

## Caveats & Revisit Conditions

- Calibrated heuristic SA scan, **not** a formal deductive exclusion.
- `R83_TRIG` (`K=41`, `FLAT41_MLE`) and `H82_TRIG` (`K=41, 58`, `UNIF26_MLE`) and `R83_UNCOND` (`K=58`) achieved exact `bt=0` control recovery; `R83_UNCOND K=41`, `H82_UNCOND K=41`, `H82_UNCOND S=0`, and `R83_TRIG K=58` did **not** reach `bt=0` under the `24 x 1.2M` scan budget and remain weakly calibrated (`UNKNOWN`).
- Reproduce with `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/sym_neighbor_swap_sa_scan.py`.
