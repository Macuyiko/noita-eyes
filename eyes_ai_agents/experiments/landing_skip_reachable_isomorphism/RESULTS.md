# Two-label landing skip fails perfect isomorphism on the Eyes' reachable states

With the shared two-label entry at raw index 3, **no
two-label landing-skip codebook can both fit the Eyes
and guarantee perfect isomorphism**. The guarantee
used here is N604's: from any two states reachable from
one initial state, the same input word always produces
the same pattern of equal and unequal output positions.
The argument allows arbitrary input permutations and
alphabet size. It uses no proposed input ties.

The nine panels all start in state (66,5), followed
by both 48 and 49 across the panels. The 1,009 modeled
emissions expose 835 distinct previous-label states.
Every one of the 83 labels appears as an older label
with at least two different newer labels. One older
label has 19 different newer labels. Each exposed state
must be reachable from the shared start in any fitted book.

## Repeating one input

Let f be the permutation selected by one input, and
let the state be (a,b). If b differs from f(a), repetition
never skips. Numbering outputs from one, they are

    output[2j-1] = f^j(a)
    output[2j]   = f^j(b)

If b equals f(a), all steps skip and follow one orbit.
The observed middle coverage means an ordinary reachable
state is available at every older label for any f.

Suppose two labels occupy cycles of different lengths.
Choose ordinary states beginning with labels in the
shortest and longest cycles. In the shorter cycle of
length l, outputs 1 and 2l+1 agree. In the longer cycle
those slots differ. Since two cycles exist on 83 labels,
the smallest has length at most 41. This yields a word
of length at most 83.

If all cycles have the same length, primality of 83
leaves the identity or a single 83-cycle. In the latter
case use the older label with 19 observed middles.
At least 18 ordinary states have distinct phases
b = f^d(a), with d from 2 through 82. In an ordinary
trace, outputs 1 and 2(84-d) agree, as do outputs
2 and 2d+1. Either equality characterizes that
phase among ordinary states with the same older label.
The shorter test lengths for the 81 possible phases
are exactly the integers 4 through 84. Thus among any
18 phases one can be distinguished within 67 outputs.

Only identity maps remain. They would all emit the
older label, 66, at the common root. The observed
first emissions 48 and 49 already contradict that.

## The complete N970 books

Every one of the 148 input permutations across the
four fitted books has a three-output counterexample
from actual panel states. For example, in the first
all-ordinary book, input 0 repeated three times yields

| State before cell | State | Outputs |
| --- | --- | --- |
| W1[75] | (36,13) | 36, 21, 36 |
| E1[34] | (0,40) | 65, 58, 13 |

The audit replayed the input prefixes for both states
from (66,5) and checked the two output patterns. The
books remain complete reversible fits of the exposed
trace and all 93 ties. Their agreement on those
particular windows does not imply a global guarantee.

## State-space scope and controls

If the guarantee is imposed over every distinct
two-label state, any nonidentity permutation on more
than three labels fails within four repeated inputs.
For a cycle of length at least four, choose the older
label in that cycle and compare a newer label one step
backward with one step forward. The backward state
repeats output 1 at output 4, while the forward state
skips along the cycle and has distinct outputs there.
For a nontrivial cycle of length two or three, compare
forward-adjacent entry with a newer label from a
different cycle. The first output repeats after two
or three steps only in the forward-adjacent state.

All 5,900 nonidentity permutations on sizes four
through seven exhibited the predicted universal
failure. The identity controls and one-register
translation control preserve equality patterns.
A ten-label landing-skip control using translations
in two five-label components is globally decodable
and preserves patterns on its 50-state reachable
orbit. That example shows why the 83-label coverage
argument cannot be replaced by a generic claim about
all restricted orbits.

The independent audit checked 235,968 small
state/permutation recurrences, every 83-cycle phase
test, all literal states and all archived book
counterexamples. Input hashes and raw zero-based,
header-inclusive, half-open coordinates are recorded.
If the original cipher only produces some exact
isomorphs, the family remains compatible. No historical
plaintext was recovered.
