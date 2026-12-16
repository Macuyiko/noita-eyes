# All 44 selected Eyes patterns have independent local witnesses

All 111 body windows of length 5 through 10 that contain at least two
repeated cells can arise individually under the 83-card swap-and-rotate
model with D=33, right S=8, and K=41. These windows represent 44 distinct
equality patterns. Entry decks were allowed to vary across windows, so
joint compatibility over a panel or the corpus remains unresolved.

| Dataset | Windows | Patterns | Forward witnesses | Reverse witnesses |
|---|---:|---:|---:|---:|
| N913 uniform source | 115 | 83 | 70 | 13 |
| N913 biased source | 94 | 73 | 72 | 1 |
| Eyes | 111 | 44 | 41 | 3 |

The forward screen uses distinct initial card origins. A previously read
label fixes the origin and therefore the head on its next appearance. A
fresh label must read an unused origin. Relabeling the entry deck preserves
these constraints. The forward direction used 200,000 nodes on each of the
17 cases where it stopped without a witness. The separately declared
reverse pass found witnesses for all 17, using at most 41 nodes per case.
The three target reverse searches used 10, 11, and 11 nodes. The difference
reflects the order of the constraints and the chosen head enumeration.
The separate forward and reverse plans preserve the original budget results.

The reverse search follows from the physical inverse. The emitted card is
at position h+D+S in the post-deck. Swapping it back by D and rotating left
by S restores the previous deck. Shifting the reverse slot coordinates by
D+S restores a front read window. The audit checked every witness in the
forward physical direction, using card-position maps. It also reconstructed
all selected intervals from the complete corpus and both source datasets.
The small-fixture checks compare both directions with complete enumeration
of legal input words. All data were exposed before the screen.

All 1,036 actual cells were loaded. Window selection uses raw zero-based,
header-inclusive, half-open intervals and tests body-only windows. Longer
windows and constraints shared across windows are outside the screen.
Source, key, corpus, plan and code hashes are in result.json and reverse.json.
Run run.py, reverse.py, and check.py with Python from this experiment directory
in a fresh copy to reproduce the saved outcomes. The Eyes remain unsolved.
