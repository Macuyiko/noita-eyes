# Two E2 input ties suffice for the one-parent exclusion

A checked proof contradicts the uncapped, single-parent three-slot
physical model on E2 raw [39:110) under just these two input equalities.

| Input positions declared equal | Observed ciphertext labels |
| --- | --- |
| E2[54] and E2[89] | 31 and 18 |
| E2[55] and E2[90] | 13 and 72 |

The 71-cell interval has an UNSAT proof with both ties and clause-checked
SAT with either single tie. The proof also holds on full E2 [3:118).
Trimming either one endpoint, [40:110) or [39:109), gives SAT with both
ties in this relaxed formula. This is endpoint and tie inclusion
minimality for the selected obstruction. SAT checks are witnesses to
the uncapped Boolean relaxation.

There were five SAT and 25 UNKNOWN single-tie cases on whole E2 in the
frozen short discovery scan. Of the first 14 adjacent pairs, two were
SAT, 11 UNKNOWN and the selected pair UNSAT. These results give no
global minimum over ties or positions. The preliminary uncapped
untied full E2 case and fixed-recipe planted H1 replay both pass.

The proof auditor regenerated the full and local CNFs byte for byte,
checked both proofs again, and saved the local 4,214-clause DRAT core
from the 190,173-clause formula. Same canonical corpus, all 1,036 cells
exposed, raw zero-based header-inclusive half-open coordinates. No
specific pool size, crib, common reset, or H2/H3 assumption. The two
input equalities remain alignment hypotheses.
