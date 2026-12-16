# N702: concrete rotate-and-swap unread-pivot recipe, frozen-key test

Frozen before evaluation,2026-11-12. N701 was a redundant corollary ofN699,
not new family evidence. Next distinct identifying question: does the frozen
N70027-triple chart fit a simple physical update, rather than arbitrary
relative permutations? No partition refit or key selection after failure.

Recipe:n cards with3faces and an unread position0. Input(i,k),i1..n-1,
k0..2 emits cardID atpositioni with face(orientation_i+k)%3, rotates that card
by+1, then swaps it with position0. Two auxiliary inputs emit separate fixed
symbols and leave normal state unchanged. Distinct readheads allow exact
decryption from knownstate; updatesinvertible. This is a genuine simpleXGAK
category:threeface inputs atoneposition sharethe same update.

Consequence:the most recently emitted normalcard occupies unreadpivot, so
the next normal output cannot show that card, even after identityaux inputs.
After deletingauxiliary outputs, no consecutive normal symbols may share
a triple. This holds for arbitrary initialdecks/orientations/per-panel resets
and any subset of normalinputheads; it is a necessary test, not plaintext.

Apply only to frozenN700/N699triples andaux14/82. Use body positions[1:L),
1018immediatepairs beforeauxdeletion, full1036solecorpus retained. Raw0based,
header-inclusive/half-open. Skipfirstsymbol only as explicitnecessarysubset,
not an established header role. Record all forbidden endpointpositions and
auxiliary gaps. Failure excludes THIS fixedchart for THIS recipe, not all
triplepartitions/C3wreath or generalXGAK. Passing not a recovered inputkey.

Calibration:exhaust n2/3 all cardorders,3^norientations and every length3input
word (normal3(n-1)+2aux), exact encrypt/decrypt/inverse-state and normalcard
taboo. Also exhaust allstatepairs andoneinput for equivariance on tiny n2,
n3(optionalbudget permitting), compare explicitstate-renaming of83slotfaces.
16fresh n27 nine-panel full-shape sources, random inputs andinitialstates,
no resampling;allmusthavezero forbidden normalcard repeats.16negatives modify
one adjacentnormal pair to differentface ofsamecard, keepingliteralCTdouble
countunchanged, mustfail. These are mechanicscontrols, not null-significance
or unknownpartition/plaintextrecovery. No hard/soft fit on actual.

N173scalar83cardpivot swap/lettermap andN635/N689pair-valued pivots are related
but distinct:hereonecard has3outputs and samecard/differentface repeats give
an extra falsifier absent from scalar-no-identical-CTdoubles. Do not rerunold
homophonicEnglish fitting or call this a wholly new pivot idea. Budget30sec,
stdlib, no native workers. Independent audit physicalstate transition/oracle,
roundtrips/negative/taboocertificates, rawcorpus/chart binding/hashes. Ledger/
verify. Code is a prototype of the hypothesis, not the recoveredNoita cipher.
