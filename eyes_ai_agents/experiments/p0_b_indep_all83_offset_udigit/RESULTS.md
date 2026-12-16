# B-Independent All-83-Offset P_0 Screen (`U_digit = R^c` + Arbitrary Alphabet Offset)

- **Ledger ID:** `N1303`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_all83_offset_udigit.py` (24-thread Numba).

## Motivation & Model

Closes TWO structural blind spots of prior `50.2B` `B`-independent `P_0` screens (`N1268`–`N1301`), which assumed `shift_t0 in {0, 1}` and hardcoded alphabet offsets `{0, 1, 32}`:
1. **`pos 0` digits `1..9` stepping by ANY cyclic shift `U_digit = R^{c_dig}` (`c_dig in 0..82`)** (motivated by `n`-Class XGAK digit-group hypothesis where digits form a distinct class from letters).
2. **ANY contiguous alphabet starting offset `off in 0..82`** (e.g., digits-first `0..9, SP, a..z`, uppercase-first `A..Z, a..z`, ASCII-0, or an initial cut `R^c` of the deck), across BOTH `SP`-before-`a..z` (`lay=0`) and `a..z`-before-`SP` (`lay=1`).

Let $C = (\text{off} + c_{\text{dig}}) \bmod 83$. For every opening pattern where `E1` or `W2` hits space at `pos 3, 4, or 5` (all 6 patterns: `E1[4]=SP`, `W2[4]=SP`, `E1[5]=SP`, `W2[5]=SP`, `W2[3]=SP`, `E1[3]=SP`), looping over `p1 in 0..25` uniquely pins `(s, C)` in `O(26)` operations per deck without an 83-fold loop, while remaining **100% independent of `B`**. Every hit also records `harc` (minimal cyclic arc width in `0..82` containing all 9 `pos 0` header slots; `harc = 8` for contiguous digits `1..9`).

## Planted Calibration

- `PM_FLR_BWD`, `seed=1600000321`, `U_digit = R^{47}` + digits-first offset `off=11` (`C=58`, `s=35`, `harc=8`): **`found=True` (`code=112`, `C=58`, `harc=8`)** (`PASS`).

## Results (`160M` seeds × `14` PRNGs = `2.24B` decks = `185.9B` effective `(deck, offset)` pairs)

Seed range per PRNG: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| PRNG | Decks | Raw Hits | `hi_prec` | `harc <= 18` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `PM_FLR_BWD` | 160M | 673 | 663 | 0 | 19.16s |
| `PM_FLR_FWD` | 160M | 653 | 648 | 0 | 12.92s |
| `PM_MOD_BWD` | 160M | 670 | 660 | 0 | 13.56s |
| `MSVC_BWD` | 160M | 696 | 689 | 0 | 11.97s |
| `MSVC_FWD` | 160M | 644 | 636 | 0 | 12.53s |
| `MSVC12_BWD` | 160M | 696 | 689 | 0 | 10.48s |
| `GLIBC_BWD` | 160M | 709 | 701 | 1 (`one_/on_`, `harc=16`, out-of-alph) | 15.02s |
| `GLIBC_FWD` | 160M | 666 | 660 | 1 (`set_/se_`, `harc=16`, out-of-alph) | 11.03s |
| `MINSTD_BWD` | 160M | 652 | 643 | 0 | 13.10s |
| `MT19937_BWD` | 160M | 718 | 712 | 0 | 19.06s |
| `MT19937_FWD` | 160M | 686 | 675 | 0 | 26.26s |
| `MULBERRY32_BWD` | 160M | 644 | 634 | 0 | 15.92s |
| `LUA54_XOSH256_BWD` | 160M | 671 | 659 | 1 (`and_/an_`, `harc=18`, out-of-alph) | 18.08s |
| `XORSHIFT64S_BWD` | 160M | 679 | 671 | 0 | 15.18s |
| **Total** | **2.24B** | **9,457** | **9,340** | **3 (all noise)** | **214.28s** |

- All `3` hits with `harc <= 18` are random 2-letter/3-letter `code=21` collisions with out-of-alphabet post-word bytes (`[29][54][48]`, `[30]u[45]`, `[45][34][37]`). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Plain `R^s` opening (`pos 1..5`, first space at `pos 3..5`, any arbitrary unknown `B in S_83`), all `83` cyclic offsets `C = (off + c_dig) mod 83`, `SP`-before-`a..z` & `a..z`-before-`SP`, across `160M` seeds × `14` PRNGs (`2.24B` decks = `185.9B` deck-offsets).
- **Revisit condition:** Reopen only for `OMIT_PREV` all-83-offset, non-`R^s` `U_digit` (not cyclic), non-`R^s` `U_0`, non-contiguous alphabets, or unsearched PRNG seeds.
