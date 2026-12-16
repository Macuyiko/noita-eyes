# N1543: Inverse/Scatter Convention (`new_deck[B[i]] = deck[i]` -> `B^{-1}`) & `PRNG10 OMIT_PREV` Sweep

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Motivation:** Prior PRNG, keyword, and physical `B` sweeps tested only the pull convention (`new_deck[i] = deck[B[i]]`), never the scatter convention (`new_deck[B[i]] = deck[i]`, algebraically right-action by `B^{-1}`), nor `OMIT_PREV` on modern engine PRNGs (including Noita's exact LuaJIT 2.1).
- **Model:** Arbitrary-$P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1`, `no_adj=True`, `max_wlen=12`):
  - **Part 1 (`INV` Scatter `B^{-1}`, Plain `K=27`, ALL `32` zero-repeat strides `[26..57]`, `cap=150k`):**
    - `INV_PRNG10_32S`: all `3,297` inverses of Noita LuaJIT 2.1 + 9 modern engine PRNG `B`s (`N1538`) x `32s` = `105,504` rules.
    - `INV_NONCAT237_32S`: all `237` inverses of `N1525` programmer/Noita-keyword `B`s x `32s` = `7,584` rules.
    - `INV_PHYS_MOB_KW_32S`: all `2,874` inverses of physical/grid/Möbius/$\mathbb{F}_{83}$/RC4/SwapChain/KeyedCol/HashSort `B`s (`N1538`) x `32s` = `91,968` rules.
  - **Part 2 (`PRNG10_OMIT_22S`, `K=27 OMIT_PREV`, all `22` viable OMIT strides `[9..19] U [64..74]`, `cap=200k`):**
    - All `3,297` `PRNG10` `B`s x `22` viable OMIT strides = `72,534` rules.
- **Total:** `277,590` completely 0%-tested arbitrary-$P_0$ rules (`398.7s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB DIRECT SCATTER LUAJIT42 s27` (direct `new_deck[B[i]] = deck[i]` emitter): **`status=1`** (PASS)
- `CALIB OMIT LUAJIT0 s13`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `INV_PRNG10_32S` (`3,297 B^{-1}` x `32s`) | 105,504 | 105,504 (100.00%) | 0 | 0 | 52.9s |
| `INV_NONCAT237_32S` (`237 B^{-1}` x `32s`) | 7,584 | 7,584 (100.00%) | 0 | 0 | 2.5s |
| `INV_PHYS_MOB_KW_32S` (`2,874 B^{-1}` x `32s`) | 91,968 | 91,968 (100.00%) | 0 | 0 | 32.7s |
| `PRNG10_OMIT_22S` (`3,297 B` x `22` OMIT strides) | 72,534 | 72,534 (100.00%) | 0 | 0 | 310.5s |
| **Total (`N1543`)** | **277,590** | **277,590 (100.0000%)** | **0** | **0** | **398.7s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `277,590` tested arbitrary-$P_0$ rules.
- Double-space, `K != 27`, `INV(PRNG10)` in `OMIT_PREV`, and arbitrary unstructured `B` remain outside scope.
