# N2318  |  Seed and glyphs

Exposed exploratory comparison. No split or fitted parameters. Raw zero-based panels including headers and all 86 staggered rows. Fixed recovered plaintext, deck reset per panel, same starting deck across panels. The update permutes slots independently of labels, so relabeling the observed ciphertext via the inverse original deck and a fresh deck is exact. Checked direct forward encryption for four states, every real glyph, and an all-center control whose run exceeds every simulation.

The null samples one million distinct Park-Miller states uniformly without replacement excluding 234899046. For each statistic the two-sided p doubles the smaller inclusive tail with add-one correction. Bonferroni covers the 13 tests here, not historical exploration. Horizontal windows overlap within rows. Mirror compares opposite ends of each row swapping left and right, ignoring the middle. Diagonals join adjacent rows at half-column offsets. Center triples are horizontal, independent of triangle boundaries.

| Measure | Actual | Mean | Central 95% | Two-sided p | Adjusted |
|---|---:|---:|---:|---:|---:|
| center | 774 | 773.57 | [712.0, 836.0] | 0.99538 | 1.00000 |
| up | 739 | 748.96 | [687.0, 812.0] | 0.77548 | 1.00000 |
| right | 699 | 711.84 | [651.0, 775.0] | 0.70528 | 1.00000 |
| down | 490 | 486.73 | [437.0, 538.0] | 0.90631 | 1.00000 |
| left | 406 | 386.89 | [341.0, 435.0] | 0.43967 | 1.00000 |
| horizontal_equal | 620 | 588.69 | [536.0, 644.0] | 0.26455 | 1.00000 |
| diagonal_equal | 1160 | 1150.19 | [1079.0, 1223.0] | 0.79582 | 1.00000 |
| longest_horizontal | 6 | 5.71 | [4.0, 8.0] | 1.00000 | 1.00000 |
| horizontal_triples | 146 | 114.32 | [86.0, 146.0] | 0.05447 | 0.70816 |
| facing_RL | 99 | 96.17 | [74.0, 121.0] | 0.81722 | 1.00000 |
| away_LR | 89 | 95.87 | [73.0, 121.0] | 0.61888 | 1.00000 |
| mirror_row | 283 | 304.71 | [270.0, 340.0] | 0.23126 | 1.00000 |
| center_triples | 51 | 38.66 | [22.0, 60.0] | 0.22227 | 1.00000 |

## Files

The supplied directory contained 23,707 files including Git metadata. Read all 2,984,076,780 bytes without errors. Searched for decimal, hex (upper/lower), ASCII, UTF-16 LE/BE, raw 32-bit LE/BE for the state, one state before and after, and placement constant. No textual hits. All four distinct byte hits fall inside FSB5 audio packets. Four duplicates match the bank hashes in Git LFS. No archive unpacking or executable analysis. No evidence of a deliberately stored seed.

Reproduce from repository root with uv run --no-project --with numba python -B experiments/seed_visual.py then python -B experiments/seed_assets.py and python -B experiments/seed_packets.py. See same-stem JSON files for data, hashes and offsets.

- seed_assets.json f797ae2b40186efb4dd795b7038193382b28d018647debf724daec8c48f868af
- seed_assets.py c29e4ad3aae25f2fe4e6fe1ea90ea4532168b6246795e7f2655b5ade29dbc6b8
- seed_packets.json ec4ac2779b425516775161af850dd45cf13e4ee109cf5bf0f7cf66d2ed4d967e
- seed_packets.py e9704b1fa2239983e3337e064e8299f6674254cb12252a98c2ba5a2607df01b2
- seed_visual.json 70d3b6b4944f78a87c2f3602d1346a62a02ce25e293f06172f89bce15829a24e
- seed_visual.py 208b796ae1158f701df55f0c57c3179bc84e62d94369f48a9a854984ee9234ed
