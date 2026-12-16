# N707: frozen partition, same-panel exact position history

Frozen2026-11-13 before evaluation. Test the N706 final partition without refit.
In the N702 recipe, card swaps ignore face choice. For any proposed initial
body pivot H, track each card's current position by the card initially there:
R(c)=c initially, head=H. For normal output c, its selected-position carrier
is R(c); then R(head)=R(c), R(c)=H, head=c. c=head is forbidden. Auxiliary
outputs preserve state. An arbitrary initial deck order is a bijective
renaming of these carriers into positions; it cannot make distinct carriers
select the same position. Normal selector position must repeat for equal
full selectors, regardless of face orientation or offsets.

For E2[40:71)~E2[75:106), process entire body[1:L) for all27 initial H.
Compare carriers at each aligned cell; auxiliary outputs compare exact label.
Failure for every H rejects this fixed partition under that one equal-input
hypothesis. Passing is necessary only: face-offset equality and cross-panel
initial deck coupling remain untested. Header function is not assumed.

This extends the N173 carrier induction to27 card identities, free initial
body pivot and2identity auxiliaries. It does not repeat its83scalar variable
header-pivot language search. No language fitting or key reselection.

Calibration: exhaust n2..4 all initial deck permutations and length4 selectors
(n-1 normal positions +2 auxiliary outputs); compare carrier output with
direct physical deck positions. Independent auditor replays that universe
and binds ordered receipt. Known full-recipe source keys706000/706001 must
admit their actual body pivot; also evaluate frozen N706 fitted partitions
separately. Same exact all-H enumeration on real and controls, no optimization.
Budget30sec standardlibrary. Hash allinputs/code/results. Entire actual corpus
1036 remains soledata/corpus.json. Zero-based/header-inclusive/half-open.
Already exposed data and selected equal-word hypothesis, no blind prediction.
