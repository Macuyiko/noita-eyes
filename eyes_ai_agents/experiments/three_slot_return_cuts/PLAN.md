# Expose return implications directly to the four-parent solver

Keep N991's full 115-cell E2 body, 30 H1 ties, symbolic up-to-four
backbone, 83-card deck and unnamed cap37. Keep its exact CNF prefix.
Add two proven redundant constraints, based solely on physical
three-cycles and observed output labels.

For a lag-two return, either child, child, parent with a head
attachment, or parent, child, child with a tail attachment, must
occur. Encode the alternatives explicitly for named and anonymous
children. For other positions forbid those same alternatives.
For every ciphertext return up to lag seven, at least one input
must recur within the span. If all inputs in a span are distinct,
the first emitted card remains in its tail or moves to the head
of an already-used input, and cannot emit again. Express input
repeats by a same-named pair or an anonymous chain's next-use arc.

Check the two implications by exhaustive physical tiny charts and
known pinned full replay. Use the same N991 plant, then the actual
target with the cuts. PaInleSS 12 workers, 30s pinned, 85s blind
and actual in parallel, using the same native configuration and
25s outer margins. Require independent replay of any witness.
No gate permitting a native UNSAT to count as a proof. No causal
speedup attribution across runs. Canonical 1,036 cells exposed,
zero-based header-inclusive half-open positions.
