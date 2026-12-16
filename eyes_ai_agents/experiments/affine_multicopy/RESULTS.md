# Two reversible affine registers can replay all five Caboose copies

Use the four full N1056 copies W1[34:57), W1[64:87), E2[39:62), E2[74:97)
and the partial fifth copy E1[34:50). Test the hypothesis that their
aligned input symbols are identical. All 108 ciphertext cells were already
exposed. Positions are zero-based, header-inclusive and half-open.

For each input u, allow an arbitrary invertible affine update
`x -> A[u] x + B[u]`. Use a shared injective scalar output chart. The lower
bound also allows input-dependent affine readout slopes.

## One register is impossible

At aligned offset 2 the five outputs are (20, 33, 19, 30, 26). At offset 3
they are (14, 25, 47, 22, 14). With the same input, the distinct W1[36] and
E1[36] outputs imply distinct states at offset 2. The shared invertible
update preserves this distinction. At offset 3 the readout slope has to be
nonzero because W1[37] and W1[67] emit different symbols on the same input.
In one dimension a nonzero slope is injective. It cannot then emit 14
from both the first and fifth states. This holds over any field and uses
only the specified two equal-input steps across three copies.

## Two registers suffice for these local traces

Give the five copies fixed reference points
`(0,0), (1,0), (2,1), (3,-1), (0,1)` over F83. A common affine functional
at each tick has value z at the first point and axis differences s and t.
Its outputs at the other points are `z+s, z+2s+t, z+3s-t, z+t`. The seven
last offsets have no fifth observation and only constrain the first four
outputs. These conditions are linear equations on a shared unknown
permutation of output labels. Two chart values can be set to 0 and 1 by
affine normalization. CP-SAT supplied a full chart on the first tested
geometry. The first-attempt plant on the same geometry also fit without
pinning its chart.

Complete each tick's row (s,t) to an invertible two-by-two frame. The
change between successive frames, including the required shift of their
origins, gives the shared affine update. Assign the 23 aligned offsets
the distinct inputs 0 through 22, allowing each to select its fitted update.
The output chart value equals the first state coordinate plus the input
modulo 83. The known state thus determines the input uniquely. The
independent audit replays all 108 actual outputs and checks bijectivity
of all 23 updates on all 6,889 states.

This exact local minimum distinguishes the obstruction in N1070 from
input-selected affine dynamics. Two registers can account for the full
five-copy pattern when each input may select an independently fitted
update. The construction uses separate local entry states, a fitted chart,
and one distinct input per offset. It supplies no common-reset key, natural
plaintext, or evidence that an affine cipher generated the Eyes. Reusing a
small update table across independently aligned passages would constrain
the model in a way this local fit does not.

The finite search budget was one second with 16 workers for each of at
most 64 predetermined shapes, stopping at the first witness. The
generated control had five seconds at the same first shape. There was no
held-out split because the objective was exact feasibility of the exposed
block. The receipt pins the corpus and producer hashes and stores the
entire witness.
