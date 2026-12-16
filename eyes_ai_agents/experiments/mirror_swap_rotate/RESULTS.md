# Read, swap with a mirror slot, then rotate

Use one shared 83-card starting deck. Read any slot i in
[0,K), emit its card, swap slots i and A-i, then rotate
right by S. All positions are modulo 83. This differs
from the fixed-distance Naugam swap because the second
slot is reflected about a fixed midpoint.

The emitted card lands at A+S-i. Writing T for
(A+S) mod 83, the structural no-double condition is
T >= 2K-1. Thus the maximum width for a setting is
(T+1)//2, at most 41. At S=0, the read window and its
mirror touch at most 82 initial positions, so the common
deck cannot emit all 83 observed labels. Widths one and
two fail the literal prefix forks under a common reset.

## Unknown starting deck

Track each card independently through the full panels.
On its own emission it must be in the read window and
must move through the mirror swap. On other emissions,
it can move by rotation or be the passive swap partner.
Intersect its starting locations across all panels and
require an injective assignment of cards to starting
positions. This is a necessary condition. Different
card histories may use different read slots at a tick.

Then track six pairs of cards, sharing the actual read
slot across both histories at each tick. Require each
pair to have some common starting positions across all
panels. Other pairs can still follow incompatible move
histories. All six pairs retain the true offsets of the
six physical controls.

| Framing and width | Settings | After one-card root matching | After six coupled pairs |
|---|---:|---:|---:|
| Ordinary, each maximum | 6,396 | 2,514 | 2,506 |
| External, each maximum | 6,396 | 2,547 | 2,537 |
| Ordinary, 37 | 820 | 768 | 768 |
| External, 37 | 820 | 768 | 768 |

A rejection at maximum width also excludes narrower
windows at that setting. The coupled filter contributes
no new width-37 exclusion. An independent reference
enumerates physical heads to verify every new pair-test
rejection, along with surviving cases. The scalar audit
replays all planted decks and samples every nonempty
one-card result category.

## Exhaustive decoding of two starting-deck families

Test two complete families at all offsets, maximum
legal widths and deck cuts. The first is an affine
numerical chart, with every nonzero scale and arbitrary
intercept. The second ranks eyes lexicographically
after every permutation of the three coordinates and
every common relabeling of the five directions. It has
720 uncut charts. Each full key fixes the input stream.

| Framing | Affine numerical cases after first-read test | Eye-order cases after first-read test | Complete fits |
|---|---:|---:|---:|
| Ordinary | 11,808 | 89,872 | 0 |
| External | 11,538,384 | 101,312,640 | 0 |

Two planted keys, one per family, enter a blind search
on seven panels. The searches return three and four
training keys. In each case, only the generating key
decodes all 232 reserved plant symbols exactly. The audit
recounts all parameter grids and independently replays
every target cut that passes the first-read test in the
ordinary frame, plus a fixed sample in the external frame.

The actual target is data/corpus.json. All 1,036 cells
are loaded, with the 1,027 body cells used when the
first symbol is external. No guessed input equalities,
language, or unseen target split is used. All coordinates
are zero-based, header-inclusive and half-open. Code,
inputs and output hashes are pinned. Starting orders
outside the two tested families and the unresolved
offsets remain open. No key or plaintext is recovered.
