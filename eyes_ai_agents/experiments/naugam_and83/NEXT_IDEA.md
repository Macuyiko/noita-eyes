# Candidate next encoding: explicit slot-value Boolean swap circuit

Not implemented/tested. Inventory before a new plan/search. Relevant checked
leads: N668 uses persistent Z3 slot arrays (QF_ABV), whereas N826 encodes
binary per-card POSITIONS and modular arithmetic. Neither report describes
the direct fixed-slot mux network below. Do not claim that a broad historical
search proved it absent; inspect remaining relevant ledger entries first.

Keep exactly the same Naugam physical model, parameter scope and initial83!
key. Represent the CARD ID in each fixed slot as7 Boolean bits, retaining
all identities throughout. Root IDs constrained0..82 and pairwise distinct.
At each known CT edge c, introduce41 one-hot plaintext head bits H_i, and
require H_i => parent_slot[i] == c (bitwise). From the parent slots, perform
41 sequential conditional swaps:

    for i in0..40:
        conditional_swap(H_i, slot[i], slot[(i+D)%83])
    rotate slot references rightS

Exactly one H is true; only its physical transposition occurs, even though
candidate endpoint pairs overlap. A swap's two outputs must read its SAME
pre-swap pair; do not accidentally encode two sequential assignments.
Output-read conditions use the ORIGINAL parent state, before the network.
Rotation is reference rewiring, no gates. This is a complete explicit
finite bit circuit, no symbolic SMT arrays or arithmetic state transports.
Root permutation plus swaps preserves all identities without per-state
AllDifferent constraints. Whether that loses too much propagation is a gate
question, as N851 showed for a different exact compression.

One7-bit controlled swap uses14 mux output bits, each4 CNF clauses, unless
simplified. Full source0's708 training edges would therefore give406392 mux
output bits and1625568 swap clauses. Add roughly29028 head variables,
28320 sequential-AMO auxiliaries,23821 root-XOR auxiliaries,581 root bits;
read constraints203196 clauses, head-AMO/ALO84960, root-XOR95284,
root-inequality3403 and root-range3735. Rough unsimplified totals about
488k variables/2.02m clauses, not a measured encoder result or recovery claim.
This could avoid the millions of occupancy rows/long MIP presolve. Smaller
CNF is not itself a reason to claim recovery (N826).

Before native unknown fitting, freeze a plan and validate literal mux truth
tables, known physical complete assignments against every CNF clause,
all tiny initial keys versus physical replay (including impossible controls),
and parent-prefix sharing. Then run the same two29-card recovery gates with
explicit key/reserve checks and resource budgets. Only a passed29 gate
justifies a separately frozen full83 gate. Painless16/Kissat tooling exists
from N825, but revalidate its immutable image/config and actual CPU/memory
before reuse. This note is an untested candidate, not a model result.
