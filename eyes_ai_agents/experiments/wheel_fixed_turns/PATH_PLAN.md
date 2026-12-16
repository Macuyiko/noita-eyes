# Bitset path score for extending the width-37 wheel

Keep the N1195 width-37 step-37 raw-1 model. Start from the N1196 bounded
solver's corresponding 24-cell plant and Eyes keys. Fit successive depths
28, 32, 36, 40 and 44, stopping each series at its first nonzero optimum
found. Run Eyes only through the passing control depths. Search eight
deterministic restarts of 80,000 proposals each per depth, six Numba
threads, with parameters fixed in the implementation. A proposal swaps
two initial ranks or flips the sign at a readable slot.

The score is the sum of minimum bad reads per panel. At a legal read the
transition is exactly the keyed direction. At an illegal read count one
bad read and allow either direction, so search gets a signal from
subsequent reads. Stop tracking after five bad reads per panel and charge
six beyond that. Charge three for bad reads inside the previously fitted
prefix. A zero score recovers a physically valid reversible common key.
A nonzero result cannot exclude the model. Use an independent unbounded
state-path dynamic program to verify retained scores and physically replay
every zero with the frozen key, including its later failures. Verify the
bitset operations across the 64-bit boundary with seeded differential tests.
Only `data/corpus.json` supplies target data, all previously exposed.
