# N1551: First-Ever Non-Space-Trigger `2-Class` XGAK — Single-Letter (`'a'..'z'`) & 2-Slot `{Space+Letter}` / `{Letter+Letter}` `B`-Triggers (`15,936` arb-$P_0$ rules)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_nonspace_trigger_2class_xgak.py`.
- **Model (0% previously tested)**: Completely **unbracketed** `2-Class` XGAK where the non-cyclic shuffle $B$ is triggered by a **non-space letter** (or 2-slot letter/space trigger set $T_B$) rather than solely by Space (`p == 0`):
  - On $p \in T_B$: $P \leftarrow P \circ B$; on $p \in [0..26] \setminus T_B$: $P \leftarrow P \circ R^s$.
  - **Zero** `d=0,3,8` pinning; `B`-triggers allowed inside `privW` (all `16` masks), `privE` (all `512` masks), `d=4..7`, and `gapE` (all `256` masks); adjacent `B`-triggers allowed (e.g., `"ee"`, `"oo"`, `"tt"`); `E1` differing positions narrowed only to full `[0..27)` alphabet; arbitrary $P_0 \in S_{83}$, Plain `K=27`, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, `cap=250,000`.
- **Scope**:
  - `SINGLE26_TOP8`: ALL `26` single-letter triggers `'a'..'z'` (`p == k`, `max_B_run=2`, `max_nonB_run=34` — no 12-char gap limit!) $\times$ `TOP8` flagship $B \times 32$ zero-repeat strides `[26..57]` = `6,656` rules.
  - `ETAOIN_REM35B`: Top-6 English letters `'e','t','a','o','i','n'` $\times$ remaining `35` catalog $B \times 32s$ = `6,720` rules (completing ALL `43/43` catalog $B$ on `'e','t','a','o','i','n'`).
  - `SP_PLUS_ETAOIN`: 2-slot triggers `{Space, ch}` for `ch in "etaoin"` (`max_B_run=3`, `max_nonB_run=12`) $\times$ `TOP8 B` $\times 32s$ = `1,536` rules.
  - `PAIRS_VOW_TOP`: 2-letter triggers `{e,a}`, `{e,t}`, `{e,i}`, `{a,o}` (`max_B_run=3`, `max_nonB_run=20`) $\times$ `TOP8 B` $\times 32s$ = `1,024` rules.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 3/3)
All three planted calibrations included real `B`-triggers inside `privW` and `d=4..7` plus adjacent triggers (`"ee"` / `"ae"`) and long non-trigger gaps (`17` chars):
- `[CALIB SINGLE 'e' M0 s35 (ee + 17-gap)]`: **`status=1`**
- `[CALIB B_VOWELS5 FO s35 (adj V in pW) ]`: **`status=1`**
- `[CALIB TWO-SLOT {sp,'e'} FO s27       ]`: **`status=1`**

## Results (`651.4s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `SINGLE26_TOP8` | 6,656 | 4,124 | 61.96% | 0 | 2,532 | 239.5s |
| `ETAOIN_REM35B` | 6,720 | 3,791 | 56.41% | 0 | 2,929 | 299.1s |
| `SP_PLUS_ETAOIN` | 1,536 | 351 | 22.85% | 0 | 1,185 | 71.1s |
| `PAIRS_VOW_TOP` | 1,024 | 236 | 23.05% | 0 | 788 | 41.6s |
| **Total** | **15,936** | **8,502** | **53.35%** | **0** | **7,434** | **651.4s** |

## Scope & Caveats
- **`8,502/15,936 (53.35%)`** arbitrary-$P_0$ non-space-trigger `2-Class` rules are **exact `NO`**, **`0` `SAT`**.
- **`7,434` `CAP`** rules (mainly from enumerating all `16 x 512` unbracketed `privW x privE` masks at `cap=250k`) remain strictly **`UNKNOWN`** (not excluded).
- Larger multi-letter trigger sets (`VOWELS5`, `ALPH_HALVES`, `EVEN_ODD`), higher caps, `OMIT_PREV`, and non-catalog $B$ remain outside scope.
