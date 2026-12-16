# Post-evaluation finite-cap corollary, not a changed original test

The original unsaturated LZW test stays rejected. Its producer and results
are not retuned. After seeing the explicit E5 repeated-pair certificate,
consider separately a dictionary that stops adding at capacity N, but never
deletes entries or changes code meanings. This variant is independently
motivated by the observed83-symbol output range, but neither capacity83
nor any LZW relationship is established.

At output boundary i (relative zero-based), initial size K has grown to
min(N,K+i). If a pair's first occurrence at i is followed later by the
same pair, that first occurrence cannot have installed its extension:
otherwise greedy parsing forbids the later boundary, even after freezing.
Hence K+i>=N is necessary for this particular saturated variant.

Compute this exact bound for N=83 from all recorded repeated-pair witnesses,
under the same two start conventions. No new fit, dictionary reset, model
selection, or change to the original failed gate. Also exhaust finite-cap
LZW on binary lengths0..14, caps3..6, verifying every repeated output pair
first appears only after dictionary saturation. A separate checker replays
the raw E5 witness and the arithmetic. This corollary does not address
clears, evictions, packed bytes or arbitrary dynamic code naming.
