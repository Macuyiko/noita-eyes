# Global perfect isomorphism requires a large reversible state space

A finite reversible transducer that guarantees exact
ciphertext isomorphism for every repeated input word
and every pair of starting states on one reachable orbit
has a regular transition action after equivalent states
are identified. Under the candidate main-window ties it
requires at least 204 distinguishable states. Adding
repeat-only Caboose raises the bound to 210, and full
Caboose raises it to 228 for all four gap pairs. Both
entry conventions give the same bounds. No key is
claimed at those sizes.

## Why the group action is forced

For each input, let the update be a permutation of the
states and let the emitted eye be an arbitrary function
of the source state and input. Arrival-state output is
included by composing that function with the update.
Two states are equivalent if every future word emits
the same string. Quotienting by this relation preserves
permutation updates and transitivity on the orbit.

Follow two states synchronously under the same inputs.
All pair states reachable from this pair can return to
it, since each update is a finite permutation. Thus any
two selected emissions from that pair orbit can appear
in one common-input word. Perfect isomorphism implies
that the observed left-to-right correspondence over
the whole pair orbit is one bijection. Otherwise those
two emissions would violate equality in one string.

Now suppose a transition-group element fixes one state
s. For any t it takes (s,t) to (s,g(t)) in the same
synchronous orbit. The two right states must emit the
same outputs for every future word, because both use
the same correspondence with the left trace from s.
In the minimal quotient they are equal. So a group
element fixing any state fixes every state, and the
transitive action is regular.

Identify those states with the transition group, with
updates acting on the right. Left shifts commute with
every update. The same pair-orbit argument gives an
induced permutation on the eyes for each left shift.
These eye permutations compose according to the left
shifts. For a fixed input, its outputs over all states
form one whole orbit under this eye action. Consequently
two inputs' output sets are either equal or disjoint.

## The corpus certificate

Build the graph joining eyes tied to the same input.
A connected component is contained in a single eye
orbit. The main-window component has 68 eyes. It has
69 with repeat-only Caboose and 74 with full Caboose.
The E1/W1 stutter correspondence fixes eye 13 and
takes 51 to 26 to 20 in that component. Thus the
stabilizer of 13 contains an element of order at least
three. Eight stutter-fixed eyes are in the main-window
component, and nine when Caboose is included. The same fixed-and-moved certificate rules
out an abelian group at any size, since an element of
an abelian transitive action fixing one eye fixes all.

If the stabilizer has exactly three elements, the
stutter element has order three. On an orbit of size n
it fixes |N(H)|/3 eyes, where H is the stabilizer of
order three and N(H) is its normalizer. This follows
by counting cosets whose conjugate stabilizer contains
the element. The count is a proper divisor of n and
is congruent to n modulo three. With nine known fixed
eyes, this excludes n=69 and n=74.

At n=75 the state group would have order 225. Its
Sylow-5 subgroup P is normal since the number of such
subgroups divides nine and is one modulo five. A
Sylow-3 subgroup Q contains H and is abelian.
The group is P semidirect Q. An element of P can
normalize H only by centralizing it, since the
quotient by P preserves each element of H. Thus
the number of fixed eyes is 3 times |C_P(H)|.
A cyclic order-25 P has no order-three automorphism.
For P=F5^2 any nontrivial order-three automorphism
has no nonzero fixed vectors. The fixed-eye count
would therefore be either 3 or 75, both impossible.
This gives the full-policy lower bound of 228.

The theorem assumes a global guarantee, not just the
observed exact isomorphs, and treats the plaintext
alignments as hypotheses. The word search completed
through six moves and did not strengthen the stutter
witness. Raw map paths, a nonabelian six-state plant
and 1664 tiny reversible transducers were checked.
The arithmetic check independently enumerated the
order-three linear actions on F5^2. A local module
name conflict was fixed before the arithmetic run.
All 1036 corpus cells loaded and previously exposed.
Hashes and coordinates are in the receipts.

