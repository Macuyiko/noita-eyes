# Trimmed repeat-supported Cluster-1 cores still reject all 536 flagship R3 rules

**Zero of 536 flagship R3 rules survive Cluster 1 even after stripping all 13
zero-repeat overhang cells and removing the 3-cell self-overlap, with
completely arbitrary starting decks `P0 in S_83` and zero timeouts (`CAP = 0`).**
This confirms that the exclusions in N1208 and N1209 were not artefacts of
greedy maximal-isomorph flank overhang.

## Trimmed repeat-supported coordinates (`data/corpus.json`, raw zero-based)

Every boundary pair in both trimmed windows repeats inside its own core:

- **Private fork:** `W1[25:30)` (5 free bits) and `E2[25:35)` (10 free bits)
  — up to 32,768 pairs.
- **`H5_trim`:** `W1[30:52) ~ E2[35:57)` (22 cells, 15 edges, `R=7`; strips
  1 leading cell `W1[29]` and 5 trailing non-repeat cells `W1[52:57)`).
- **`W1S_trim`:** `W1[34:60) ~ W1[64:90)` (26 cells, 20 edges, `R=6`,
  period 30; strips 1 leading cell `W1[33]` and 6 trailing non-repeat cells
  `W1[60:66)`, eliminating the 3-cell overlap `W1[63:66)`). Gap `W1[52:64)`
  is 12 free binary flags.

## Results (12 threads, `nodeCap = 100M`, `secCap = 30s`, common raw-1 reset)

| Group | Rules (`P0 in S_83` free) | `NO` | `SAT` | `CAP` | Wall time |
|---|---:|---:|---:|---:|---:|
| All 184 N1067 maximal-window settings (`REV_TAIL`, `FARO82`, `MONGEAN`, `INV83`) | 184 | 184 | 0 | 0 | 94.5 s total |
| Remaining N1048 all-82-stride `K=27` rules (`j=0`) | 237 | 237 | 0 | 0 | (incl.) |
| N1048 space-last `j = K-1` (`K=27, s in 27..56`; `K=37, s in 37..46`) | 115 | 115 | 0 | 0 | (incl.) |
| **Total (Eyes)** | **536** | **536** | **0** | **0** | **94.5 s** |
| **Global random relabeling control** | **536** | **536** | **0** | **0** | **95.3 s** |

## Calibration and audit

- **Four overhang-breaking arbitrary-deck plants (`run_trimmed.py`):**
  deliberately put DIFFERENT plaintext in the stripped overhang cells
  (`W1[29] != E2[34]` and `W1[52:60) != E2[57:65)`), so N1208's full-window
  premise is false while `P2_trim` holds. All **4/4** recovered the **exact
  generating fork pair** and replayed physically.
- **Wrong-rule discrimination:** 40 wrong compact rules tested on two plants
  (80 tests) gave **0/80 false positives** (51 `NO`, 29 `CAP`).
- **Audit:** `audit.py` verifies all SHA-256 hashes, compressed per-rule
  receipts (`tier1_Eyes_out.txt.gz`, `tier1_rename_out.txt.gz`), exact tallies,
  and independently replays all 4 overhang-breaking plants via a separate
  card-position codec.

## Scope and strategic conclusion

Excluded (conditional on `H5_trim + W1S_trim` equal head words and common
raw-1 body reset): all 536 flagship `(K, j, s, B)` rules with any starting
deck `P0 in S_83`. Together with N1208 and N1209, this justifies pivoting
out of `K <= 41` zero-homophony R3 into genuinely distinct mechanisms:
homophonic `K = 83` right-update models (`R1`) and wide-alphabet (`K > 41`)
repeat-skipping right-update ciphers.

Reproduce: `uv run --no-project python -B experiments/cluster1_trimmed_cores/run_trimmed.py`
and `audit.py`.
