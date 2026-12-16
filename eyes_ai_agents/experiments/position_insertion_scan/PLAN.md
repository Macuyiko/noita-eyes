# Position readout and fixed-slot reinsertion

Each panel starts with the same ordered deck of 83 latent identities.
Decoding maps an eye x to position r=(ax+b) mod 83, reads that card,
and removes and reinserts it at fixed position k. Arbitrary initial
card names are absorbed into the static reading of the identities.
Reflection gives an equivalent descriptor with
(a,b,k) replaced by (-a,82-b,82-k), with all counts modulo 83
where appropriate. Exhaust the 282,449 representatives per framing.

Selection uses repeated ordered, nonidentical bigrams after decoding
the first seven panels. Identical transitions on a shared raw prefix
count once. Freeze the best 32 by training score and lexicographic tie
break, then count pooled frequency products between training and
reserve for nonidentical pairs. The two previously examined reserve
panels are W4 and E5. Preserve all full raw input.

Use two fresh homophonic English prose plants of matching lengths with
an 83-card chart, random seed, and unequal interior destinations. To
match the absence of raw doubles, the encoder chooses uniformly among
homophones that do not repeat the previous raw value. Only attempt target
ranking after the same unassisted search ranks the two planted keys
first and recovers the reserved latent codes. If the gate passes,
compare to the two existing N1127 directed-pair-preserving controls
with the same budgets and frames. This is a retrospective ranking
test. Language, text, and placement are hypotheses.
