# Full physical search for one swap per eye

The single full139 run ended UNKNOWN (timeout after 600.09 solver
seconds in Z3 5.3.3). The compiled model contained 918 distinct
nonempty ciphertext prefixes, 14,625 symbolic card positions, and
16,642 assertions. No key or exclusion was obtained.

The model takes a shared reset, one arbitrary transposition or
identity per eye and 27 phase, and up to 83 symbols. A permutation
of read slots pairs the two phases, so each ciphertext read has
exactly one inverse for a complete key. The solver imposes the
75-distinct-phase-zero-swaps bound. Equality groups retain their
hypothetical status. The input is all 1036 exposed cells, with raw 0
external. Solver group coordinates are zero-based body indices.
No held-out prediction or language mapping was attempted.

The six-card fixture produced a physically replayable key. The
same-state negative was unsatisfiable. A separate exhaustive
three-card oracle matched the solver on eight fixtures, four SAT
and four UNSAT. An independent checker reconstructed the prefix
and required trajectory counts and verified input hashes. These
checks establish small-case compatibility and encoding coverage
without demonstrating recovery at the target scale. Hashes are
in result.json and audit_hashes.json.
