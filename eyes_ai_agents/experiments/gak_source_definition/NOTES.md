# Original local GAK model definition: bounded source check

The original local solver README points to SPEC.md. SPEC section 1 uses
`g_next = P_a compose g` and `c = lambda(g_next^-1(0))`, hence
`c_i = Q_m(P_a0^-1 compose ... compose P_ai^-1(0))`.
This is the ordinary fixed-position permutation / emit-after model up to
inverses and coordinate conventions. It does not supply a separately specified
independent-read-head XGAK construction or a new identified Noita mechanism.
Section 13 correctly warns that a plaintext generator need not act as a
permutation on the visible ciphertext labels alone.

README lines 226–227 assert that literal agreement at one offset implies
coincident hidden states. That implication is false under the given equations.
A direct three-point counterexample is recorded in receipt.json: states identity
and (1 2) both output 0, but applying the same next generator (0 1) produces
outputs 1 and 2. The distinction survives embedding into 83 points by fixing
all other points. This is an observation ambiguity, not a Noita key or proof
that the actual cipher uses hidden states.

The README also calls the first symbol a non-stream header as a consequence of
its analysis. That is not adopted here: the baseline retains its function as
unknown, and a complete ordinary-model compatibility witness already exists.
No legacy exclusion, crib, group identification, or solver result is imported.
The local documents are campaign sources, not original community definitions;
no authorship or nomenclature authentication follows from finding them.

Decision: the source check supplies no new mechanism to pursue. Do not restart
the old solver or treat the README assertions as established deductions. The
Discord mix-in remains low-weight. This is a routine source clarification,
not a new baseline finding or a cipher-family exclusion. No search, fit,
statistical control, evaluation split, or ledger experiment was performed.
Exact source and corpus hashes and the direct counterexample are in receipt.json.
