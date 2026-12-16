# Exact repair of the best direct coloring

Use the best archived direct-search assignment at each degree.
Constrain every graph vertex to a color and retain all original
incompatibilities and naming pins. Ask the exact solver to
retain the incumbent colors as assumptions. On an assumption
conflict, release every incumbent pin in the returned core.
Continue on the same formula with the smaller assumption set.
This relaxes search initialization and never relaxes the
coloring or ciphertext constraints.

Test a one-change planted near-key at each degree, then run
the same procedure on the blind incumbents. Use a maximum of
64 queries and 30 search seconds per case. If a degree fully
recovers either blind planted assignment, apply the same direct
search and repair to the matching Eyes table, with the same
budget and options. A known near-key repair does not pass the
blind gate. Every SAT model must pass exact graph, full state,
inverse and trace replay checks. An exhausted assumption search
does not exclude the table. No held-out claim.

The first attempt's thread-based solver interrupt overran the
wall limit on the first blind control. Its process was stopped
before either Eyes table ran. Switch to 5,000-conflict slices
on the same incremental solver. If an assumption query needs
more than one slice, continue with the same assumptions up to
the same wall limit. This bounds responsiveness without
changing the model, input, ordering, or 64-core cap.
