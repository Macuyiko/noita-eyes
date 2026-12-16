# N705: frozen cyclic candidate fails physical entry-card transport

The N704 partition is incompatible with the N702 rotate-selected-card/swap-pivot
recipe under the four frozen equal-input-word hypotheses. This excludes that
partition under those assumptions, not other partitions or the recipe family.

At E4[58:90) ~ E5[59:91), the preceding normal outputs are E4[57]=25 and
E5[58]=26. They belong to cards A=[25,56,71] and B=[10,26,66]. Equal selector
words require the entry pivot A to map to B. Inside the word, the observed
56 -> 5 edge instead requires A to map to C=[5,13,78]. B and C differ.
No completion of the unobserved card map, face orientation, or initial deck
can repair this conflict for the frozen partition and word hypothesis.

The other three entry tests admit card-map extensions. At E1/W1, the arbitrary
stored completion fails, but another completion succeeds: this is explicitly
not counted as a partition rejection. The test concerns card identities only;
previously emitted faces need not correspond after different prefix selectors.

Calibration and independent audit passed: 6,608 exhaustive partial-permutation
extension cases and 72,900 physical two-card cases. Enforcing raw predecessor
faces would falsely reject 48,600 physical cases. Both genuine full-recipe
control keys pass all four entry tests; both fitted N704 control partitions
fail. Thus the fitted search remains a necessary-condition relaxation, not
recipe-key recovery. Runtime was 0.134 seconds, standard library only.

All 1,036 symbols came from data/corpus.json, unchanged. Positions are
zero-based, header-inclusive, half-open; body is [1:L). The four hypotheses are
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
Data and candidate were previously exposed. No prediction or plaintext claim.
The frozen plan, exact input/code hashes and completions are in result.json.

- Corpus SHA256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Frozen N704 native key SHA256: 37e223304d8b0a815336e44308155dd05f604193c17eac9158a45e88bb87993d
- Result SHA256: 090efffb088ab047db95f322c7bd4082af3dcd74ea0bd26af6a262ef10d322fb
- Independent auditor SHA256: a0655e244cddb5cab1965f40a63c2e3e7d00f6e11807b2dbb9c7e72bf32c0ef1

The next stronger search can include these card-only entry constraints during
partition inference. Appending raw predecessor-face edges would be incorrect.
Even a pass would leave complete physical prefix states and equal decoded
selector histories to establish.

## CP-SAT phase diagnostic for the upstream N704 candidate

The saved actual_000.log explicitly records search starting at 1.28 seconds
with 16 workers. Native wall time was 4.30354 seconds, with 112,092 reported
branches and 4,002 conflicts. This candidate was found after genuine search,
not solely in presolve. The 1.28 seconds includes presolve and model loading;
it is not a separately measured pure-presolve duration. No native solver is
used by N705 itself.
