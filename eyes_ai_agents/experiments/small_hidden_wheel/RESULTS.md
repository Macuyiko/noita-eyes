# The five-copy stutter needs three hidden states in a stepped wheel

Use a shared injective chart q from the 83 symbols to residues mod 83.
A wheel with anchor x reads selector p at q(c)=x+p, then moves
x to x+s(h,p). The hidden state h updates by a permutation depending
on p. Neither update depends on x. This lets the decoder recover p
from the current anchor and ciphertext. Reversibility follows
because the old h can be recovered at known p before subtracting
the step. The lower bound below permits arbitrary selector width,
arbitrary step values, and separate starting states for the copies.

Use the N1056/N1071 local equal-input hypothesis on W1[34:57),
W1[64:87), E2[39:62), E2[74:97), and E1[34:50). The target corpus
has 1,036 cells and only these 108 previously exposed cells enter
the local test. Coordinates are zero-based, header-inclusive and
half-open. There is no assumed language, reserve or fresh forecast.

## Two states are impossible

If the hidden states of aligned E1 and W1 coincided, identical
inputs would keep their anchor difference constant. Their ciphertext
differs at aligned offset 2 and agrees at offsets 3 through 15.
So they must enter the passage in distinct hidden states. The
input-selected permutations keep them distinct throughout.

In the 13-cell agreement their anchors coincide. To remain equal,
the two different hidden states must prescribe the same step for
each of the 12 transitions. If these are the only two hidden states,
every other copy also takes the same steps. All relative charted
outputs are then constant translations across the tail.

Two observed relative maps in that tail do not commute. Write A
for the map from the early W1 copy to the later W1 copy, and B for
its map to the early E2 copy. A(B(19)) is 9 and B(A(19)) is 63.
Translations commute, so two states are impossible even in an
arbitrary chart. Only those three copies and the partial E1 copy
are needed for this certificate. The same argument applies to
translations of any abelian wheel. A common-reset controller
whose hidden transition depends only on tick count is also
incompatible with the stutter hypothesis, since E1 and W1
are at the same raw offsets throughout.

## A three-state reversible local witness

Enumerate all 37 set partitions of the five copies with E1 and the
early W1 copy in distinct classes. For any pair assigned the same
class, chart differences must be constant throughout their overlap.
These differences must also stay constant within the two stutter
classes combined during the 13-cell agreement. The corresponding
homogeneous equations on q force collisions in all eight two-state
partitions and nine of the nineteen three-state partitions.

The first remaining three-state partition has a full physical
replay. It starts the three copies W1[34:57), W1[64:87), and
E2[74:97) in hidden state 0, E2[39:62) in state 1, and E1[34:50)
in state 2. All 108 observed values are reproduced with one
shared chart and a 23-slot read window. A single distinguished
input cycles the three hidden states. All other inputs leave the
hidden state unchanged. Every step lies in [23,60], so the
model never emits equal adjacent symbols, including off the
fitted trace.

The witness has separate fitted entry anchors and uses a distinct
input at every aligned offset. It therefore constrains local
capacity only. It does not show that this step table reaches
these entries from one common initial state across the full
messages, or that it decodes any natural-language plaintext.

The finite budget was the complete set-partition enumeration,
then five seconds with 16 workers per surviving partition at
width 23 until a physical witness was found. Two generated
positive controls exercise the chart equations, one with two
states and one with four. The independent audit generates the
partitions using all assignments, tests collision certificates
in the dual row space, checks all 108 decoded cells, and tests
invertibility on every full wheel/hidden state for each of the
23 inputs. Exact input, source and witness hashes are pinned.
