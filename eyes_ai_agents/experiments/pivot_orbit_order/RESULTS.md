# N752: saved geometry failures are not rescued by a different common order

**The four recent candidate charts are natively infeasible even with an entirely
unknown common initial deck.** Both supplied true source charts recover a full
physical fit in0.310/0.151s. This is a known-chart diagnostic; large native
infeasibilities are not independently certified, and no actual chart/key/message
is recovered. No cipher-family exclusion follows.

## Do the candidates repeat the same card-renaming geometry?

A chart assigns every output label to one of78pairs or5static auxiliaries.
For each card, collect its12incident output labels. The sorted list of13such
sets, plus the auxiliary-label set, is a complete invariant under global card
renaming. Equality pairs corresponding incident sets into a card bijection,
which must replay every labeled pair. This avoids mistaking name changes for
new geometry. Auxiliary slot names have no physical effect and the saved
charts already use canonical auxiliary naming.

* N737:670saved source737000 charts occupy663orbits; only7repeat an earlier orbit.
* N751:4saved source750000 charts occupy4orbits.
* None is in its generating source chart's orbit.

Thus card-name repetition is not the main explanation of these saved candidate
counts. Different from the generating chart does not itself mean incompatible:
other physical keys might exist. The whole-order refit below tests compatibility
for the four recent representatives, rather than assuming the generating key
is the only possible key. Older663orbits are not all refitted here.

## Whole-order physical refit

Read N644/N645before proposing a symbolic-order search: that idea was already
tested unsuccessfully. N646's sparse supplied-chart position model subsequently
solved its fresh controls quickly. This experiment uses that formulation,
augments it with all four command-word equalities, and changes the question to
the previously failed geometric charts. It does not redo the historical gate.

Same sorted two-read13card/static5aux cipher, all9panels/all1036cells, common
unknown initial deck including its pivot identity, all66normal commands allowed,
no language, alphabet cap, initial-order hint or geometric-chart changes.
Equal decoded commands mean equal selected position pairs, or the same static
auxiliary label. The four identical-input words remain hypotheses.

|Chart|Native status|Native seconds|Reached search|
|---|---|---:|---|
|Known source750000|OPTIMAL|0.310|yes|
|Known source750001|OPTIMAL|0.151|yes|
|N751candidate0|INFEASIBLE|0.041|no: presolve|
|N751candidate1|INFEASIBLE|0.028|no: presolve|
|N751candidate2|INFEASIBLE|0.070|no: presolve|
|N751candidate3|INFEASIBLE|0.337|no: presolve|

OR-Tools9.15.6755,16workers,seed752,60second cap per full case, no retries.
The four rejects have zero reported branches/conflicts. Here presolve settles
the fixed-chart model; no long search budget is being spent in presolve. Known
source witnesses independently replay all2072cells and every command tie; both
recover identity reset for these supplied charts. This is supplied-chart
recovery, not unknown-chart or natural-language recovery.

A global renaming of a candidate chart corresponds to renaming the unknown
initial deck, so the whole-order question is constant on each orbit. The native
infeasibility scope therefore covers that chart under any common initial order,
not just the identity order that failed N751's literal replay. This statement
retains its native-verdict qualification: no large UNSATcertificate was saved
or independently checked, and no formal orbit nogood was added to another search.

## Checks and next implication

Thirty-two small n3..5fixtures compare native outcomes with exhaustive initial
deck enumeration, including common-input ties and static auxiliary cells.
All agree. An independent auditor imports no producer, computes the orbit
invariant through incidence bitmasks, replays all7duplicate card bijections,
independently enumerates the32small cases, and forward/backward decodes all
2072known source cells. It checks model-input/log bindings and confirms that
large native rejects stopped before search. Audit PASS for these checks;
it does not independently prove the large native rejections.

All actual data and saved candidates were exposed. All1036sole corpus cells
are read/hash-bound, with raw zero-based/header-inclusive/half-open coordinates.
Source750000/1are CT-conditioned71command traces with artificial33step resets,
matching the actual stutter but not other map/component profiles. Their quick
supplied-chart recovery does not establish actual unknown-key difficulty.
Exact source/candidate/code/chart/model/log hashes are retained.

The actionable distinction is between a geometry and its initial-order
embeddings: a full unknown-order check can reject a bad proposed geometry in
fractions of a second on these examples, whereas growing fixed-order prefix
circuits previously consumed most of a180second phase. This is a different
subproblem and dataset treatment, not an isolated speed comparison.

A prospective next fitter could canonicalize the full card-renaming gauge in
the geometric master, then test one unknown common order per geometry. That
would require its own calibrated protocol and sound rejection handling; it
has not been run here. The puzzle remains unsolved.
