# N754: certified conditional exclusion of two seven-card cyclic readouts

**No common chart exists for the ordinary or deck-parity-twisted S7 cyclic-triple
actions under the four selected relative-action/input-word hypotheses.** The
exact actual CNF has an independently accepted UNSATcertificate. This excludes
these readout actions under those premises, not all seven-card/state-machine
ciphers, general XGAK, any particular alignment, or a language. No plaintext,
historical key or actual mechanism is recovered.

## Construction and model

Seven cards have7*6*5/3=70cyclically ordered triples: (a,b,c),(b,c,a),(c,a,b)
are one output; reversing their orientation gives another. A concrete reversible
33command example selects nonpivot i<j<k, emits their identities in cyclic order,
then0<-i<-j<-k<-0. There are20normal commands plus13static auxiliary commands.
Normal outputs cannot repeat their underlying three-card set on the next normal
step, including across static auxiliary steps. Auxiliaries can repeat their
own labels; universal no-doubles is not asserted for all input strings.

`prototype.py` contains complete encrypt/decrypt functions. Its key is an83output
label permutation. The decoder rejects cyclic orientations unavailable in the
current state; merely sorting the three selected locations would miss that
validity check. The prototype and its parity-twisted form are illustrations,
not recovered Eyes algorithms. All20four-cycle moves generate S7, checked by
complete closure of5040card permutations. The33command count is not an inferred
plaintext alphabet or letter mapping.

The tested actions on cyclic triples are:

* ordinary: apply the same seven-card permutation p to each triple identity;
* twisted: additionally reverse orientation when p is odd.

One global mode variable selects the action consistently across all four maps.
Thirteen further labels form a separately preserved output class, generously
allowing arbitrary action there. The68-label connected component is too large
for that class and must inject into the70normal outputs. This necessary
component reduction uses all1036sole corpus cells; it does not substitute a
shortened corpus. No common physical reset, initial deck, input cap or physical
update recipe is needed for the necessary relative-action test.

An independent orientation dial whose change is not coupled to permutation
parity is NOT included. Nor are arbitrary state-dependent transitions lacking
one constant relative card action per aligned word.

## Complete stutter gauge

The component includes8fixed labels13,19,21,42,44,47,49,70 and the distinct chain
51->26->20. The latter excludes an involutive card action. Enumerating all5040S7
elements in both modes shows that the only noninvolutive type fixing at least
8normal outputs is1^4+3, with10fixed normal outputs. Therefore choose p3=(0,1,2)
by card conjugacy. No input head or other relative permutation is anchored.

The independent fixed-output formula is2*(C(f,3)+n3) in ordinary mode and for
even p in twisted mode. For odd p in twisted mode it is2*n2*f, where f,n2,n3
count fixed cards,two-cycles,three-cycles. The independent enumerator verifies
all counts and the unique admissible type. Incomplete observed paths are not
assumed to close; canonical completion is imposed only after deriving p3's type.

Coordinates remain raw zero-based/header-inclusive/half-open:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
They are hypothetical identical input words, not ciphertext facts about plaintext.

## Fits and independent certificate

The CNF injects68labels into70slots. Point-membership bits are transported by
three unknown seven-card permutation matrices. Orientation changes by the XOR
of the three restricted point-inversion bits and, in twisted mode, the global
card permutation sign. The fixed stutter uses its full induced slot action.
There are17592variables and158252clauses.

Four fresh geometric controls754000..3(two per mode)match68variables, map
domains26/28/27/11,8fixed stutter labels and3+2paths. Each unknown fit succeeds
with CMS5.18.0/16threads,180second cap,no hints:0.202/0.171/0.183/0.168s.
Their known embeddings satisfy all clauses and every returned chart/action
replays. They are geometric calibration fixtures, NOT complete1036physical
sources or equal-difficulty/statistical controls. Actual data remain separate.

Actual CMSnative UNSAT arrives in0.445s. The predeclared separate Glucose4proof
producer, on the EXACTsame CNF, returns UNSAT in0.436s with14980conflicts,
23522decisions and28337proof lines, below its180s/900000conflict/2millionline caps.
Existing independent drat-trim Cchecker accepts the proof in0.580s, exit0,
`s VERIFIED`, below300s. This proof producer is not a single-worker CP-SATrun.
Native UNSAT alone was not counted as the certified exclusion.

## Independent semantic audit

An auditor imports no encoder. It independently constructs cyclic classes from
all ordered triples, reconstructs every clause in all5formulas, and compares
canonical clause multisets:791260clauses. It rebuilds the raw maps/main component,
checks all known and returned geometric charts, and705600full point-action/
orientation-parity identities. It binds the exact CNF/proof/checker/log hashes.
Audit PASS. One auditor Python closure-scope error was corrected before clause
comparison; no encoder, formula, fitting parameter or evaluated result changed.

The independent prototype checks include512orientation-covariance/admissibility
cases and8192encrypt/decrypt command round trips over random charts and initial
decks, including auxiliaries and both readout modes. These establish mechanics,
not source recovery or a solution.

All actual data were previously exposed. Exact corpus,code,plan,source,key,
CNF,metadata,native-model,proof and checker hashes are retained. There is no
blind prediction, significance claim or discovered plaintext. The point of
this result is a precise boundary for a genuinely different small construction;
do not repeat these same two readout-action fits under the same hypotheses.
The puzzle remains unsolved.
