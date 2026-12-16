# A common skip table for permutations of order dividing four

In this model every code permutation has cycles of lengths
one, two or four. Every nonreturn observation with the same
unordered endpoint pair uses the same landing mode. A skip
between distinct endpoints is a two-step jump across a
four-cycle. Its reverse two-step jump also exists. A direct
edge in either direction would collide with one of these
skips. A return instead uses a fixed point or a transposition.
At a given label a fixed point and a transposition also
collide, so a return's mode is shared by all its occurrences.

Both branches of the N968 four-cell witness passed the
projection with all 93 proposed ties. Initially the solver
chose an extra skip in each branch. Exact enumeration and
independent checking removed that extra assumption.

| Mode for {25,45} | Observed-mode assignments tested | Assignments passing | Exact projected minimum skipped cells |
| --- | ---: | ---: | ---: |
| Ordinary | 639 | 631 | 0 |
| Skip | 639 | 630 | 2 |

In the second branch the two skips can be exactly E2[101]
and E4[59]. The table counts occurrences among all 1,009
emissions. The upper bounds apply to forced partial maps
and the shared mode table. Completing those maps into one
globally consistent codebook is still open. The tie-free
projection passed as well.

## Limits on simple codebooks

Each code has at least one fixed label on the odd set of 83.
A code without transpositions has at least three fixed
labels. Different codes cannot fix the same label. Therefore
a book made only of four-cycles and fixed points has at most
27 inputs.

More generally, for (K) inputs let (m) count codes
containing a transposition and (v) count labels used by
at least one transposition. The (m) codes need distinct
transposition pairs. Any label used in a transposition is
unavailable as a fixed label since the corresponding skip
would collide. Thus

    m <= v*(v-1)/2
    3*K - 2*m + v <= 83

For 37 inputs these inequalities require at least **18 input
permutations with transpositions**, touching at least seven
distinct labels. They also give a general alphabet ceiling
of 70 under this model. Attainability of that ceiling is open.
These bounds follow from the permutation model and apply
independently of the proposed ties and skip counts.

Two new full controls demonstrate feasibility of the simpler
and mixed models on 83 labels. The 17-input construction has
only four-cycles and fixed points. The 21-input construction
adds one transposition per code. Both replay every emission
and all 93 ties. The audit checked both books in all states and
both directions, checked all learned clauses with an
independent partial-map closure, and reproduced the projected
minimums and all 1,278 candidate outcomes. The initial launcher
returned a nonzero status after producing the result file.
Independent checks consumed and verified the completed artifacts.

All inputs were previously exposed, with all 1,036 cells and
zero-based, header-inclusive, half-open coordinates. The
receipts include exact corpus, control key and output hashes.
No Eyes key, plaintext, or held-out forecast was recovered.
