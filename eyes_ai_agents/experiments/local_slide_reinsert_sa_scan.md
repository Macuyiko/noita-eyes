# N2297 — Calibrated Blind SA Scan of Short Local Card Re-Insertion / Solitaire-Style `L`-Slide Ciphers (`L = 1..8`, `82+1` & Raw-83, Zipfian-IC & Entropy-MLE)

## 1. Model & Scope

This experiment tests canonical 2-line Solitaire/card-list **short local relative re-insertion (`L`-slide) ciphers** (`pop(p); insert((p+L)%M, c)`, `S = 0`) across `L = 1..8` on both `82+1` hidden-card (`H82`) and raw-83 (`R83`) decks:
- **`H82`:** Emit `c = deck[p]`; `swap(deck[p], deck[82])`; slide `deck[p]` forward `L` slots to `(p+L) % 82` (shifting `p+1..p+L` left by 1).
- **`R83`:** Emit `c = deck[p]`; slide `deck[p]` forward `L` slots to `(p+L) % 83`.
- **Symmetry:** Reversing deck order (`q -> M - 1 - q`) conjugates forward slide `+L` to backward slide `-L`, so `L = 1..8` covers all **32 signed short slides** ($\pm 1..\pm 8$ across `H82` and `R83`). Longer slides $L \ge 10$ avalanche blind SA (`0/24` in `task-12034`) and are explicitly excluded from claimed sensitivity.
- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [local_slide_reinsert_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/local_slide_reinsert_sa_scan.py) (SHA-256 `2970ea7c0e919f80e4b682ec90e947f77372ca99c276446a4d4cd5295d286554`), `3,423.16s` runtime (`4.800B` target evals). Exact true-key roundtrip and independent endpoint re-evaluation assertions passed.

## 2. Controls (`48 x 2.5M = 120M` Evals Each, Identical Budget to Scan)

| Control | Arch | $L$ | $K$ | $\alpha$ | Obj | True $E$ | Best $E$ | `ill` | `bt` | `K` | `sq` | Exact (`ill=0,bt=0`) |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `IC_H82_L3_K41` | H82 | 3 | 41 | 1.15 | IC | -2229.9 | **-2197.53** | **0** | **0** | 50 | 103,297 | **5/48** |
| `IC_H82_L5_K41` | H82 | 5 | 41 | 1.15 | IC | -2048.5 | **-1900.11** | **0** | 2 | 55 | 90,573 | **1/48** |
| `IC_H82_L7_K41` (boundary) | H82 | 7 | 41 | 1.15 | IC | -2191.7 | -635.59 | 0 | 27 | 77 | 40,277 | 0/48 |
| `IC_H82_L4_K58` | H82 | 4 | 58 | 1.15 | IC | -1870.3 | **-1249.61** | 0 | 15 | 74 | 65,255 | 0/48 |
| `IC_R83_L3_K41` | R83 | 3 | 41 | 1.15 | IC | -1974.2 | **-1971.27** | **0** | **0** | 43 | 92,535 | **6/48** |
| `IC_R83_L5_K41` | R83 | 5 | 41 | 1.15 | IC | -2271.6 | **-2059.43** | 0 | 3 | 58 | 98,247 | 0/48 |
| `IC_R83_L7_K41` | R83 | 7 | 41 | 1.15 | IC | -2254.2 | **-1612.10** | 0 | 9 | 68 | 79,959 | 0/48 |
| `IC_R83_L4_K58` | R83 | 4 | 58 | 1.15 | IC | -1889.9 | **-1700.61** | 0 | 4 | 74 | 83,255 | 0/48 |
| `IC_NULL_H82_L3L6` | H82 | 3→6 | 41 | 1.15 | IC | -1985.6 | -704.71 | 0 | 35 | 67 | 44,555 | 0/48 |
| `IC_NULL_R83_L3L6` | R83 | 3→6 | 41 | 1.15 | IC | -2068.1 | -478.09 | 0 | 40 | 70 | 35,595 | 0/48 |
| `MLE_H82_L3_UNIF26` | H82 | 3 | 26 | 0.00 | MLE | -7539.0 | **-6516.41** | 0 | 19 | 49 | 30,601 | 0/48 |
| `MLE_H82_L3_FLAT41` | H82 | 3 | 41 | 0.80 | MLE | -7249.8 | **-6803.55** | 0 | 13 | 57 | 49,491 | 0/48 |
| `MLE_R83_L3_UNIF26` | R83 | 3 | 26 | 0.00 | MLE | -7535.0 | **-6706.44** | 0 | 23 | 45 | 33,665 | 0/48 |
| `MLE_R83_L3_FLAT41` | R83 | 3 | 41 | 0.80 | MLE | -7186.5 | **-6439.85** | 0 | 36 | 55 | 39,903 | 0/48 |
| `MLE_NULL_H82_L3L6` | H82 | 3→6 | 26 | 0.00 | MLE | -7518.6 | -6006.78 | 0 | 49 | 58 | 25,541 | 0/48 |

## 3. Target Scan (`L = 1..8`, `32` Scan Runs + `4` Deep Passes = `4.800B` Evals)

| Block (`L = 1..8`) | Scan Best $E$ (best $L$) | Scan Range $E$ | Deep (`48 x 5M`) Best $E$ | Deep `bt`, `K`, `sq` | Gap vs Controls |
|---|---:|---:|---:|---|---|
| `IC H82` | -269.90 (`L=3`) | `-269.90 .. -205.69` | **-260.24** (`L=3`) | `bt=15, K=81, sq=20,761` | `>980` worse than `K58 L=4`; `>1,630` worse than `K41 L=3,5` |
| `IC R83` | -292.38 (`L=3`) | `-292.38 .. -202.07` | **-305.65** (`L=3`) | `bt=10, K=83, sq=21,825` | `>1,306` worse than every `R83` control `L=3..7, K=41..58` |
| `MLE H82` | -5526.71 (`L=2`) | `-5526.71 .. -5368.48` | **-5540.29** (`L=2`) | `bt=49, K=78, sq=23,201` | `>976` worse than `UNIF26`; `>1,263` worse than `FLAT41` |
| `MLE R83` | -5500.51 (`L=2`) | `-5500.51 .. -5383.88` | **-5513.72** (`L=2`) | `bt=41, K=77, sq=21,397` | `>926` worse than `FLAT41`; `>1,192` worse than `UNIF26` |

- **Zero target hits (`0/32` scan runs, `0/1,728` restarts at `bt = 0`).**

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.**
- Strong/exact recovery is verified for Zipfian `H82` ($L \le 5$, $K = 41..58$) and `R83` ($L \le 7$, $K = 41..58$) and partial MLE recovery at $L = 3$ (`UNIF26`, `FLAT41`); longer slides ($L \ge 7$ on `H82`, $L \ge 10$ on `R83`), slides combined with nonzero global rotation ($S \ne 0$), triggered slides, and formal deductive proofs remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/local_slide_reinsert_sa_scan.py`. Full hashes and per-$L$ records in [local_slide_reinsert_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/local_slide_reinsert_sa_scan.json).
