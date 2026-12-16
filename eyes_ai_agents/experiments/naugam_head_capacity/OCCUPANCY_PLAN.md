# Add slot occupancy to the head-specific capacity dual

Use one nonnegative price per edge and pre-move slot,
in addition to the partner/read prices. Any physical
deck can pay at most the sum of slot prices, because a
slot holds one card. Minimize summed cost across
trajectories and common reset matching as before.
Start with unit-scaled head prices and zero slot prices.
At most 128 rounds per pair, use clipped subgradient
updates independently for both kinds of price. Test
all maximal-K23 survivors of N504 in both framings and
the example K41. If all K23 are excluded for a framing,
test all K24 survivors in that framing, then stop.
Use topology-matched plants at K23 and the example per
framing, and independently verify positive certificates.
No plaintext ties, no fitted key, exposed full corpus.
