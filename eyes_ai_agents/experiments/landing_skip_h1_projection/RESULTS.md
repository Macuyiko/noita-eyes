# E4[87] cannot skip in the H1-only cap-eleven case

Assume all 93 proposed equal-input matches, H1 translated, and
at most eleven distinct skipped trigrams in the tied windows.
Under these conditions the skip-on-landing rule must emit
E4[87] with an ordinary jump. The literal trigram is
(65,79,77). Its skip branch has an independently checked
binary RUP proof of infeasibility. The ordinary branch
remains unresolved.

The proof uses a relaxation that omits 51 skip flags confined
to translated H1, leaving 90 counted flags. A physical fit
still satisfies its projected clauses. The omitted skips
would add midpoint equations, and they would only rescale the
paired chord rows. Dropping clauses that mention the omitted
flags and counting only the retained flags broadens the scope
for a necessary test. The audit independently checked that no
omitted literal mode appears in H2 or H3, and checked every
new rank and state certificate.

| E4[87] mode | Solver outcome | New certificates |
| --- | --- | ---: |
| Ordinary | UNKNOWN at 100 seconds | 637 |
| Skipped | Verified UNSAT | 1,380 |

The split was chosen from exposed N958 transcripts. It was
the retained mode closest to half the sampled assignments,
appearing in 600 of 1,335. Both polarities were tested.
The skip formula was independently reconstructed, and its
unchanged binary proof verified in 97.9 seconds. The
launcher reported a nonzero exit after writing terminal
results, and the separate audit passed.

Both planted source modes satisfy the rank-certificate
preflight in their actual nontranslated scopes. This
experiment does not resolve the entire H1-only branch at
cap eleven. The global lower bound stays at eleven.
All data use 1,036 exposed cells, zero-based, header-inclusive,
half-open coordinates, and the same shared unique-readout book
and arbitrary ring assumptions. No Eyes key or plaintext
was recovered. Exact hashes accompany the receipts.
