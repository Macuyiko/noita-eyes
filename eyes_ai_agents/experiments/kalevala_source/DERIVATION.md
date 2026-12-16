# N54 — source rejection without choosing a ciphertext alphabet

Under the stated mixed-autokey model,

```text
d_t = q(c_t) - q(c_(t-1)) mod83 = s(p_t),
```

with fixedq and injectives, the same ordered raw pair always has the same
plaintext letter. The same necessary condition holds more broadly whenever a
shared deterministic decoder F(previousRAW,currentRAW)returns a plaintext letter.
It does NOT hold for arbitrary hidden-state ciphers.

Each panel starts with previousRAW0under this hypothesis. For t>0the previous
label is that panel's raw[t-1]; there is no join between panels. Equal pairs can
occur at different positions/panels, and those actual source coordinates are
recorded. These are conditional decoder equalities, not unconditional plaintext
observations and not the supplied isomorph alignments.

Let b_m be the sum of complete preceding panel lengths. Under the separately
stated source prior, panel m's plaintext is source[offset+b_m:offset+b_m+n_m].
For equal raw pairs at (m,t),(a,u), every candidate offset must satisfy

```text
source[offset+b_m+t] = source[offset+b_a+u].
```

Only t,u<floor(2*n/3)are allowed. Source offsets start at0and end where the full
1036letter passage fits. All source text, including front/back matter INSIDE
Gutenberg's wrapper, is included under the frozen ASCIIletter normalizer.

## Complete finite certificates

For each offset, the producer stores the index of the first violated recorded
equality, or65535if all pass. Each record contains the actual raw pair, both
panel/cell positions, and the two concatenated source positions. Exact rejection
requires a real mismatch in the pinned source bytes after frozen normalization.
No chosenq, guessedletter, likelihood, optimizer timeout or arbitrary completion
is needed.

The independent checker derives groups of equal ordered raw pairs, independently
reconstructs every source position, and vectorizes comparisons in REVERSE
constraint order, overwriting witnesses to retain the smallest failing index.
Thus every witness and candidate status is checked independently, not inferred
from a count or hash alone. Surviving candidates would proceed to unchanged
N53linear constraints; passing this filter alone is not mixed-autokey compatibility.

For the canonical target, all641990offsets fail among the first24of141recorded
equalities. This is descriptive compression of the ORIGINAL certificate order,
not a new fitted subset or an expanded model after evaluation. For example,
raw[1:3]=[66,5]in both E1andW1forces their plaintext cells2to agree under a fixed
pair decoder. A contiguous-source candidate therefore needs equality at offsets
b+2andb+101, since E1has99cells. Other repeated transition constraints eliminate
the remaining offsets; full witness arrays retain the exact reason for each.

## Conclusion and limits

If no offset passes, the conjunction of this one pinned/normalized source,
consecutive canonical chunks, resetRAW0/ordinaryfirstcells and a shared
deterministic raw-pair decoder is impossible. The stated mixed-autokey model is
a subclass, so it is impossible under the same source conjunction too.

Nothing here excludes independent excerpts, another panel order/chunking,
another edition/translation/normalization, special first-symbol handling,
different resets or higher-memory/stateful decoding. These are NOT retroactively
introduced to rescue this failed source hypothesis. The original negative
result remains exact; no historical key, meaningful plaintext or language is
recovered.
