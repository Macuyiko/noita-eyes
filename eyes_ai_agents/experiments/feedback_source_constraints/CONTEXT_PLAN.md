# All-offset E1/W1 join without Caboose ties

For the same five source pools and two normalizations,
test every complete E1/W1 passage pair with independent
starts. Only require deterministic two-ciphertext-memory
decoding with one stable character code and reversibility
at a fixed context. Equal ciphertext triples force equal
letters; equal preceding pairs with different current
eyes force different letters. Use all within-panel and
cross-panel constraints, including unaligned positions.

Filter each source start locally, then index the
cross-panel equality projections with a 64-bit hash.
Compare every surviving signature literally and enforce
all cross-panel inequalities. A hash collision cannot
accept an invalid pair or discard a valid one. If zero
pairs, the specified source/profile conjunction is
excluded for deterministic reversible lag2 decoding
without any Caboose premise. A surviving pair is only
necessary. Use a known-key synthetic source with a
shared prefix and distinct continuation. All data exposed.
