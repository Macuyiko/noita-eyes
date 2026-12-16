# N1544: `1.027M` Arbitrary-$P_0$ Scatter-Convention (`B^{-1}`) Sweep Across All `N1501` & `N1517` `B`s (`[26..57]`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1`, `no_adj=True`, `max_wlen=12`, `node_cap=150,000`), testing the **Scatter convention** (`new_deck[B[i]] = deck[i]`, algebraically right-action by `B^{-1}`) across ALL `32` zero-repeat strides `[26..57]` (incl. `s=27=K` and `s=56=-27 mod 83`):
  1. `INV_N1501_ALL32S`: ALL `28,476` unique non-self-inverse inverses of `N1501` Noita/Finnish/Hermetic keyword-seeded PRNG `B`s (`PY_STR, PMB, PMF, MSVC12, MT19937, PY` x `{djb2, fnv1a, crc32, sdbm}`) x `32` strides = **`911,232` rules**.
  2. `INV_N1517_ALL32S`: ALL `3,623` unique fresh non-self-inverse inverses of `N1517` sub-deck/block-swap/cyclic-conjugate/double-cut/PRNG-ext `B`s x `32` strides = **`115,936` rules**.
- **Total:** **`1,027,168`** completely 0%-tested arbitrary-$P_0$ Scatter-convention rules (`507.2s`, `~2,025 rules/s`).

## Mandatory Planted Arbitrary-$P_0$ Direct-Scatter Calibrations
- `CALIB SCAT PY:noita s27` (direct `new_deck[B[i]] = deck[i]` emitter): **`status=1`** (PASS)
- `CALIB SCAT PM:sampo s42` (direct `new_deck[B[i]] = deck[i]` emitter): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `INV_N1501_ALL32S` (`28,476 B^{-1}` x `32s`) | 911,232 | 911,232 (100.00%) | 0 | 0 | 442.1s |
| `INV_N1517_ALL32S` (`3,623 B^{-1}` x `32s`) | 115,936 | 115,936 (100.00%) | 0 | 0 | 63.4s |
| **Total (`N1544`)** | **1,027,168** | **1,027,168 (100.0000%)** | **0** | **0** | **507.2s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `1,027,168` rules (together with `N1543`, eliminates the Pull-vs-Scatter coding-convention blind spot across all `>55,000` tested structured/PRNG/keyword/physical/sub-deck `B`s and all `32` zero-repeat strides `[26..57]`; also implies `2,632,118` pairs via `N1338`).
- `OMIT_PREV`, double-space, `K != 27`, and arbitrary unstructured `B` remain outside scope.
