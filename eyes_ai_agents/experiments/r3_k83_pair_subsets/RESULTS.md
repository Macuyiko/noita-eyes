# N1277: Full `K=83` & All `C(82,26)~1.46e21` Scattered-`S` 3 Pair-Subsets (`3,936` Rules) and String-Seeded Python `Random` (`4,624` Decks)

## 1. Part 1 — Full `K=83` & All-Scattered-`S` 3 Pair-Subsets (Reopening `N1252`)
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** `N1252` bracketed all three `E1/W1` diff boundaries `(z[29]=1, z[32]=1, z[37]=1)`. Here we free each of the three pins in turn (`PIN_03` frees `z[37]`, `PIN_38` frees `z[29]`, `PIN_08` frees `z[32]`), allowing compound words like `"eastward"`/`"westward"` at either diff position across full `K=83` AND all `C(82,26) ~ 1.46e21` arbitrary scattered plaintext slot subsets `S`.
- **Scope:** `16` flagship `B` × `82` strides = `1,312` rules per pair-subset (`3,936` rules total, `max_wlen=10`, `no_adj=True`, full 4-map + strict 1-to-1 distinctness + `W1[63:93)` replay, `2M` node cap, `scratch/r3_k83_pair_subsets_runner.py`).

| Subset | Rules | NO | SAT | CAP | Nodes | Leaves | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `K83_PIN_03` (`z[37]` free) | 1,312 | 390 | 0 | 922 | 2,134,235,502 | 722,292,545 | 701.83s |
| `K83_PIN_38` (`z[29]` free) | 1,312 | 956 | 0 | 356 | 1,986,685,050 | 667,805,960 | 601.86s |
| `K83_PIN_08` (`z[32]` free) | 1,312 | 1,312 | 0 | 0 | 1,469,088,306 | 494,936,304 | 622.79s |
| **Total** | **3,936** | **2,658** | **0** | **1,278** | **5,590,008,858** | **1,885,034,809** | **1,926.5s** |

## 2. Part 2 — String-Seeded Python `random.Random` `B`-Independent `P_0` Screen
- Generated `4,624` unique `P_0` decks by seeding Python's `random.Random` (`version=2` SHA-512 and `version=1` legacy) with Noita/Finnish/English keywords, case variants, numbers, and two-word combinations (`B`-independent across Plain & `OMIT_PREV`, `3` layouts, `shift_t0 in {0,1}`).
- **Result:** `PYSTR_PLAIN hits = 0`, `PYSTR_OMIT hits = 0`.
