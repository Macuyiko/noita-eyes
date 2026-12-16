# Zero is not an invariant sparse marker across the primary alignments

**Observation:** in the exact repetition-pattern correspondence
E2[39:71]~E2[74:106], E2[43]=40 corresponds to E2[78]=0. Thus even one
of the strongest stored alignments pairs zero with a nonzero value.
This is ciphertext correspondence, not established plaintext equality.

**Conditional implication:** suppose a context-independent subset S of the
83 ciphertext values marks boundaries and all corresponding cells in the
three primary windows have equal boundary status. Membership must then
propagate along each aligned pair. The exact minimum closed classes are:

| Required member(s) | Minimum class size | Full-corpus marked cells |
|---|---:|---:|
| 0 | 68 | 893 / 1036 |
| 27 | 1 | 3 / 1036 |
| 0 and 27 | 69 | 896 / 1036 |

Consequently neither {0} nor {0,27} preserves boundary status even in H1;
closing these sets through all three alignments gives a very dense mark mask.
This argues against a sparse, fixed ciphertext-value marker interpretation
COMBINED WITH these boundary alignments. It does not refute separators whose
ciphertext value changes with state, a contextual marker rule, or an
interpretation where these windows have different boundary layouts.

27 occurs in none of the three windows. Its isolated class is therefore
absence of information, not confirmation that it is a marker. Likewise,
the 68-value closure is not a recovered plaintext class or alphabet bound.

The frozen windows are H1 E2[39:71]~E2[74:106], H2
E4[57:90]~E5[58:91], H3 E4[68:102]~W4[71:105]. H4 was not added.
Boundary alignment is a separate hypothesis from the inconsistent ordinary-
deck equal-input interpretations noted in CORRECTIONS.md. No input-word
identity, language, character count, cipher mechanism or key is inferred.

This was one exact exploratory implication with three starting sets, not
a fitted or statistical search. All target/windows were already exposed.
No held-out plaintext or independent replication is claimed. Tiny graph
positive/damaged fixtures precede actual evaluation. The independent checker
uses source-coordinate Boolean membership propagation rather than traversal,
checks all original equality patterns, every stored path and every forced
marked position over all 1036 cells. No optimizer or old framework is used.
No complete key-recovery capability is claimed.

All positions are zero-based, header-inclusive; intervals half-open. Sole
input data/corpus.json SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
69087ad53f716a99b879ca2f3095b3a4500ee7ea75d434da8b53524a672a0282.
Code/plan hashes and all 99 original edge witnesses are in result.json;
checker/result hashes are in check_receipt.json.

Next implication for solving: rarity alone does not warrant cutting messages
at zero. A useful marker theory needs contextual or state-dependent semantics,
or independent evidence that these correspondences do not align boundaries.
No new zero-cut, marker-subset or language-fitting sweep follows this result.
