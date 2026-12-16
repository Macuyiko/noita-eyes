# A text-free BWT format condition distinguishes the two existing header candidates

**Under the already fixed marker trail, the observed candidate is a valid
cyclic-BWT column; the W2/W4-swapped candidate is invalid at every primary
index.** No readable target string or column-sum interpretation was used as
the acceptance criterion. This is retrospective internal consistency, not
new independent evidence of authored metadata or a recovered body cipher.

N97's fixed factoradic header event leaves exactly two assignments: the
observed nine first symbols, and swapping W2/W4's third digits. The source
predicate/representation was selected after inspection; its earlier audit
and selection limits still apply. This check binds its saved survivor list,
without repeating or widening that enumeration.

N248's fixed first(a)=middle(b)+1 successor rule selects E5,E1,W1,E2,W2,E3,
W3,E4,W4 as the only valid ROTATION of native panel order, not the only trail
among arbitrary orders. It uses only the firsttwo digits, which the swap
does not change. The same fixed order and numeric collation are used for both:

| Candidate | Proposed BWT last column | LF cycle lengths | Valid primary indices |
|---|---|---|---|
| Observed | 300113422 | 9 | All0..8 |
| W2/W4swap | 300123421 | 6,1,2 | None |

Validity requires inverse reconstruction followed by an exact forward sorted-
rotation BWT with the requested primary row's string. Merely obtaining nine
digits from an inverse routine is insufficient. Every primary was tested;
there is no primary-index escape for the swapped column.

Multiple LFcycles do not generally imply invalid BWT: periodic inputs such
as000000and012012are valid with multiple cycles and duplicate primary rows.
Here both candidate multisets have counts2,2,2,2,1, whose gcd1 forbids a
periodic nine-character source. The direct full roundtrip tests, independently
replicated by matrix inversion, establish the claimed validity outcomes
without relying solely on a single-cycle shortcut.

The conjunction of the prior factoradic event, prior fixed trail and BWT
format therefore selects the observed candidate WITHOUTrequiring the exact
`!Fi` display or the retrospectively noticed358sums. This does not improve
the historical discovery chronology: BWT, both candidates and the original
`!Fi` were already known when this text-free discriminator was proposed.
The observations still reuse the SAME nine digits, not independent samples
or distinct proven header fields. No global significance or p-value follows.

**Primary0is not selected by format.** It produces the previously recorded
001123243and, under further grouping/base5/ASCII+32assumptions, `!Fi`.
All nine primaries pass for the observed column and reconstruct rotations.
This experiment supplies no independent reason to choose primary0, interpret
the display as Finnish metadata, select a body language, or adopt an FI358key.
It also gives no license to infer the body uses BWT; N260's narrow body-format
negative remains a separate result.

Before actual evaluation,642binary-word/primary cases (all binary sources
lengths1..6) pass roundtrip; invalid column01fails at both primaries; periodic
positive fixtures retain every valid duplicate primary. Independent check.py
uses iterative matrix inversion and direct forward rotations rather than LF
inverse, repeats all18actual validity checks and the642positive checks, and
checks stable-count LFcycles, primitive multiset counts, the source candidate
list/trail and hashes. No foreign code or old framework is imported.

Solefull1036data/corpus.json is loaded;9raw[0:1]symbols explicitly used and
1027bodycells unused. Coordinates raw0basedheaderinclusivehalfopen; BWTprimary
indices are a separate sorted-row coordinate. No key or plaintext is fitted.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
79b1a0f4781fecde2ad2b266cbc0c291dd34f2e25efe11d4c882c2158ae11cd6.
Code/plan/source hashes and all primary reconstructions are in result.json;
checker/factoradic-report hashes are in check_receipt.json.

This supplies a cleaner conditional format argument, but no new marker-to-body
prediction. Stop here rather than selecting new trail/collation/primary rules
or fitting language keys to turn this compatibility into a solution claim.
