# Shared-fork Mongean cannot produce the complete W4/E5 joint word

**No private history remains.** Both implementations rejected every one of
the 3,275 previously undecided mask pairs without timing out. A separate
full-grid pass also rejected the conjunction starting with **every one of
the 33,554,432 private histories**, even when the common deck immediately
before raw 21 is arbitrary. The 20 observed common opening cells are not
needed for the negative result; enforcing them cannot restore a solution.

The exact conjunction is width 37, head zero applies the specified
83-slot Mongean permutation, every nonzero head rotates by +37, and the
same deck at the W4/E5 fork. W4[21:34) and E5[21:33) are private.
W4[34:67) and E5[33:66) must then use the same head word. W4[67] is a
single extra read/update, followed by another identical head word on
W4[68:101) and E5[66:99). No assumption about what those heads mean.
The observed isomorphs do not imply those equal heads. N1068's local fit
with independent entries and N1184's 81 possible individual first
partners remain valid; neither is a common-fork fit to the whole word.

## What made the join decisive

Use absolute slots just before the insertion. An E5 symbol in a left pair
pins its W4 partner to **the same slot**. In a right pair the W4 partner's
old slot must equal **U applied to that E5 slot**, where U is the inserted
move. All nine old-to-new arrows use that *one* U. Within each connected
group of seam labels, one slot choice determines the rest. Walk backward
through the tail of the left word with these constraints in place. The
resulting short flag records apply to every private history.

On the other side compute the fork slots permitted by the two private
words, then walk forward through the head of the left word. At the meeting
point reject inconsistent fork-slot bindings, use the reverse transition
to test the right pairings, and require both observed maps to act on the
same chart of label positions. The implementation can pack and physically
replay a completed key, as it did on both plants. **On Eyes even the
necessary joint chart conditions failed**; none of the final candidate
joins needed a search over the remaining opening and right-word flags.

| Run on Eyes | From fork | From insertion | Reverse library | Private histories exhausted | Surviving relaxation |
|---|---:|---:|---:|---:|---:|
| Primary / `bridge.cpp` | 17 cells | 16 cells | 3,920 ordinary + 1,779 trigger | 3,275 / 3,275 | 0 |
| Independent / `independent.cpp` | 18 cells | 15 cells | 4,016 total | 3,275 / 3,275 | 0 |
| Independent full grid / `grid.cpp` | 18 cells | 15 cells | 4,016 total | 2^25 / 2^25, including early necessary rejections | 0 |

The primary implementation uses two sets of seam slot variables. The
independent one stores only W4 variables, expresses each relevant E5
label through one counterpart, projects the end segment chronologically
from the cut, and propagates constraints between card domains. A separate
label traversal checks each joint component. The full-grid wrapper reuses
this independent checker; it is a coverage extension, **not a third
independent kernel**. The programs produce matching conclusions, not a
formally checked SAT refutation.

Of 8,192 W4 and 4,096 E5 private flag words, respectively 3,699 and 1,949
pass the initial arm tests in the fork-only run. All 7,209,351 products
were visited. Of these, 593,740 pass the joint unary slot test and 74,008
reach the forward search after left-map propagation. Just 3,862 candidate
joins reach the final consistency check. No time or node cutoff on Eyes.
The full-grid run took about 11 seconds on this machine after compilation.

## Recovery, controls, reproduction

Both previously exposed full-size physical controls recovered a complete
common-reset key giving the correct two entire joint words, with opposite
insertion modes. The source private mask was present among thousands of
decoys; no private flag hints in the physical fitter. This is structural
replay, not necessarily identity of every unobserved card in a generator.
Reserved panels were not predicted. The independent checker retained the
two generating full schedule words when explicitly pinned for its audit.
Renaming every ciphertext card reproduced the negative counts; a
relabeling is an invariance check, not a fresh statistical observation.

Run `uv run --no-project python -B` with `run.py`, `audit.py`, `grid.py`
in this directory. Each driver builds C++ in the pinned local Docker
image and records hashes, timings and status receipts. `result.json`,
`audit.json` and `grid.json` bind the corresponding outputs. Each primary
reverse library and per-mask verdict is saved compressed. Integer flag
bits are chronological within their recorded interval. Coordinates are
zero-based, header-inclusive, half-open; no benchmark data substitute
for the full `data/corpus.json` (all 1,036 cells loaded). All observations
used here were already exposed and all right symbols were intentionally
supplied in the joint test. This is a model test, not a new plaintext,
key, language, independent unseen forecast, or general deck exclusion.
