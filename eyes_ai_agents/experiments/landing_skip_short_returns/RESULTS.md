# Short returns raise the tied-skip lower bound to eight

Under skip-on-landing, an arbitrary shared ring and any globally
unambiguous codebook need at least **eight distinct skipped
trigrams** in the tied windows if all 93 proposed input
equalities hold.

The H1 substrings (64,29,49,64) and (57,20,23,57) close
in three steps. If H1 is not translated, exactly one copy must
skip at each of the last two positions. The same side cannot
skip twice: that would use the same jump u twice and advance
three u from its repeated start, impossible for nonzero u
modulo 83. In each of the two surviving assignments the skip
alternates sides. The first input is u and the second -u.
The overlapping longer return at offsets 6 and 13 leaves
exactly those two mode assignments among its ten flags.

The local analysis enumerated all nine Eyes paired returns
of lengths three through seven, both translated and nontranslated.
It rejects assignments only upon a forced rank collision, a
forbidden adjacent displacement equality, or a forced doubling
relation between nonzero inputs. The independent audit checked
5,600 local assignments on the Eyes and 1,024 on the two
planted controls. Both generating mode assignments satisfy
the retained constraints.

## Verified cap-seven split

N950 permits at most one window to be translated. Four
independent SAT runs add the local tables and N951 interval
constraints to the previously certified rank clauses.

| Translated window | CNF clauses | New rank certificates | Result |
| --- | ---: | ---: | --- |
| None | 4,937 | 0 | Verified UNSAT |
| H1 only | 5,043 | 1 | Verified UNSAT |
| H2 only | 4,959 | 0 | Verified UNSAT |
| H3 only | 4,880 | 0 | Verified UNSAT |

The independent checker rebuilt all four formula inputs,
checked the new certificate over the original rows, and
verified every DRAT proof. The search began from the audited
library assembled in earlier runs. Three branches needed no
new rank queries. The four-way split exhausts any physical fit
within the assumed seven-skip scope because N950 excludes every
pair of translated windows.

All data were exposed and use the complete 1,036-cell traces.
Coordinates are zero-based, header-inclusive and half-open.
The bound is conditional on the proposed input matches. Eight
or more skips remain unresolved. No Eyes key or plaintext
was recovered. Exact hashes and proofs accompany the reports.
