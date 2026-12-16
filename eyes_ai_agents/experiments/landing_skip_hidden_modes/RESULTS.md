# Blind-to-mode control recovery and a ten-skip lower bound

The mode search and full reconstruction together recovered both
normalized planted rings and both books without supplied ranks,
books or mode bits. Each ring replays all 1,009 emissions and all
93 equal-input matches.

| Control | First replayable skip count | New rank certificates at that count |
| --- | ---: | ---: |
| Plant 0 | 2 | 6 |
| Plant 1 | 3 | 7 |

The controls use their own ciphertext-derived certificate libraries
from exposed experiments. The lower counts have independently
verified UNSAT proofs. These are full recovery demonstrations on
known cases, without a uniqueness or blind prediction claim.

## Eyes at eight and nine skips

The control gate passed and the same pipeline ran on the full Eyes.
All four translation cases are UNSAT at both caps. For each proof
the audit independently rebuilt the CNF, checked the original-row
rank certificates and verified DRAT.

| Translated window | New certificates at cap 8 | New certificates at cap 9 |
| --- | ---: | ---: |
| None | 0 | 0 |
| H1 only | 214 | 505 |
| H2 only | 0 | 0 |
| H3 only | 0 | 0 |

In each group, none of the assignments that reached the rank
check were free of a forced collision. No branch used a completion
diagnostic cut. Consequently, if all 93 proposed input matches
hold, any shared ring and globally unambiguous codebook in the
skip-on-landing model requires **at least ten distinct skipped
trigrams** in the tied windows. Counts at ten or higher were
outside the search. This is an exclusion of the tested caps,
with no recovered Eyes ring, codebook or plaintext.

The launcher reported a nonzero exit after all terminal data
was saved. The independent checker completed separately and
reproduced all archived formula and replay checks. Exact hashes,
full 1,036-cell data coverage and zero-based, header-inclusive,
half-open coordinates apply throughout.
