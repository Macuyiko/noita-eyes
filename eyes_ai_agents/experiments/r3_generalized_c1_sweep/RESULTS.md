# N1235 — Generalized Arbitrary-Deck (S_83) Cluster-1 R3 Sweeps (Non-Cyclic U0, Offset/ASCII Layouts, Composed R^s*B, Petri D9 Block Moves, B-Free Pure-R^s)

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Model & Scope
Exact 24-thread Numba bitmask solver (`openD` forward opening on `W1[1:25)`, backward lookahead `remW` on `W1[29:103)` and `remE` on `E2[34:118)`, `FastH5` orbit union-find with `E1[25:29)` and `E1[33:37)` resync tightening, and joint 4-map `H5 + W1S + H1 + H6` 61-symbol BFS with 1-to-1 slot distinctness) over arbitrary starting decks `P0 in S_83`.

Catalog of `43` unique named `B` permutations: Mongean (4 variants), Faro out/in + inverses, Milk fwd/inv, Reversals (`REV`, `REV_HALF0/1`, `REV_BOTH_HALF`, `REV_42_41`, `REV_ROT1`), Pile deals `2..9` (fwd/rev/inv), `MUL_m`, `INV83`, `JOSEPHUS_2/3`.

### Planted Calibration
All synthetic arbitrary-deck Cluster-1 plants matching exact Eyes `W1/E2/E1` topology passed `status=1` (`100%` recovery):
- Non-cyclic `MONGEAN_0 + R17` Plain `K=27` (`11,056` nodes)
- Non-cyclic `FARO_OUT + R17` `OMIT_PREV` `K=37` (`56,605` nodes, `0.16s`)
- Standard `R17 + MONGEAN_0` Plain `K=45` (`58,694` nodes, `0.27s`)
- Offset `A0_Z25_SP26` (`2,897` nodes), `ASCII32_UPPER` (`8,623` nodes, `0.04s`), `MULTITRIG_m4` (`450,983` nodes, `1.77s`)

## Results on `data/corpus.json`
1. **Non-cyclic `U0` (`43` shuffles x `82` `U1=R^s` = `3,526` rules/run, unrestricted spacing):**
   - `NONCYCLIC_PLAIN K=27`: `NO=3,188, CAP=0` (`45.7s`); all `338` raw leaves were involution fixed-point degeneracies (`REV_HALF/REV_BOTH/REV_42_41/INV83`).
   - `NONCYCLIC_PLAIN K=37`: `NO=2,919, CAP=0` (`57.5s`); only `3` non-involution/non-short-cycle hits (`MONGEAN_0+R46`, `MONGEAN_INV_0+R11/R78`, 18 total 4-map leaves) — exact physical distinctness audit proved **all 18 collapsed to `distinct=0` (0 valid 1-to-1 decks)**.
   - `NONCYCLIC_OMIT K=27`: `NO=3,186, CAP=0` (`93.9s`), `0` non-involution hits.
2. **Non-zero trigger slot & ASCII layouts (`43 B x 82 s = 3,526` rules each, 1-to-1 distinctness enforced):**
   - `A0_Z25_SP26` (`ORD={0..25}, TRIG={26}`): `NO=3,526, SAT=0, CAP=0` (`15.2s`).
   - `A0_Z35_SP36` (`ORD={0..35}, TRIG={36}`): `NO=3,521, SAT=0, CAP=5` (`38.1s`).
   - `A0_Z25_SP82` (`ORD={0..25}, TRIG={82}`): `NO=3,526, SAT=0, CAP=0` (`7.6s`).
   - `ASCII32_UPPER` (`ORD={33..58}, TRIG={0}`): `NO=3,526, SAT=0, CAP=0` (`7.8s`).
   - `ASCII_RAW_MOD83` (`ORD={65..82,0..7}, TRIG={32}`): `NO=3,526, SAT=0, CAP=0` (`7.7s`).
3. **Composed per-step + space updates `U1 = R^s o B` and `U1 = B o R^s` (`7,052` rules per `K`):**
   - `K=27`: `NO=7,052, SAT=0, CAP=0` (`22.8s`).
   - `K=37`: `NO=7,030, SAT=0, CAP=22` (`63.4s`).
4. **Petri D9 block moves (`REV_PREF_c`, `REV_SUFF_c`, `CUT_REV_c` for `c=4..80` step 2 x `82` `R^s` = `9,594` rules per `K`):**
   - `K=27`: `NO=9,575, SAT=0, CAP=19` (`12.3s`).
   - `K=37`: `NO=9,514, SAT=0, CAP=80` (`31.3s`).
5. **`B`-free pure-`R^s` (zero triggers inside self-isomorph windows):**
   - `W1[33:96)` (`W1S`), `E2[39:106)` (`H1`), `W4[34:101)`, `W2[1:60)`, `E3[1:60)`, `W3[1:60)`: `0/82` strides feasible at `K=27` (and `0/82` on full `W1[1:103)` and `E2[1:118)` at `K <= 45`). The two `K=37` survivors `{19, 64}` on `W1S`/`H1` are an artifact of `19*35 == 1 (mod 83)` and fail all independent panels.

## Revisit Condition
Scoped to Cluster-1 `H5+W1S+H1+H6+E1` exact alignments, single-trigger binary updates over the listed `U0`/`U1`/layout catalogs, and `CAP` items remain `UNRESOLVED`. Unknown arbitrary `B in S_83`, multi-trigger updates, wide `K >= 42` `OMIT_PREV`, `K=83` BPE/homophonic (`CAP=3,448/3,526` at `w7`), and non-R3 mechanisms remain open.
