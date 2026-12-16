# Two holds and one rotating81-card active row

Concrete short construction:83 distinct eye cards,81 active positions and
two holds. Input selects a fixed read position p in the contiguous window
0..m-1, emits A[p], exchanges it with one hold chosen by the input, then
rotates all81 active positions left1. Readout is reversible if every input
has a distinct read position and its hold choice is fixed. For exclusion
relax the hold choice to an arbitrary per-step schedule. Shared arbitrary
initial layout/reset across panels; no plaintext equalities or language.

Before eye c first emits at local time t, an initially active c has never
been selected/swapped and its position is(q_c-t)mod81. Therefore this must
be in0..m-1 in every panel containing c. An initially held card cannot emit
at time0; otherwise grant it either hold without any release constraints.
This is deliberately a necessary relaxation, not a complete cipher fit.
An83-way perfect matching of card-to-initial-position domains is necessary.
No matching gives a Hall-deficit exclusion; a matching is unresolved.

Evaluate allm1..81, separately for raw payload offsets0,1,2. Finite243
domain/matching problems; no optimization or parameter selected after fit.
No alternate strides or head-set shapes. This is distinct from N323's
one-hold-per-input architecture (where active size depends on m), and from
the already excluded N237 one-buffer clock. No N139/N631 solver extension.

Controls: eight fresh physical target-length sources at m1,2,5,13,27,37,55,81,
holding route pmod2 and random arbitrary initial keys. No coverage conditioning;
unseen labels retain all positions. The true initial position must belong
to every derived domain, and the same matching algorithm must retain it.
Exact source/input/key hashes recorded. Tiny direct physical arrays and
all six-step words n3..6, valid active/hold sizes with two holds, verify
first-active position invariant. Independent checker reconstructs target
domains, every Hall witness and every relaxed matching. No significance,
key recovery or prediction follows. Full1036 corpus; payload counts named.
All data exposed; raw coordinates zero-based/header-inclusive/half-open.
