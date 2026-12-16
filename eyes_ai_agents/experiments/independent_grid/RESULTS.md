# N696: independent-coordinate grid also rejected natively

Two separate nine-card coordinate actions do not rescue the four selected
equal-input hypotheses in the tested model. Native CP-SAT returns INFEASIBLE
for an arbitrary81-cell chart plus2 separate extras, with independent S9 row
and column permutations. Both full-size controls recover complete charts.
No independently checked full-size UNSAT certificate was obtained here; this
is a calibrated native rejection, not a certified general cipher exclusion.

## Model and distinction

Two9card states emit one card identity from each, with reversible fixed
position updates. Repeating an input word induces a row permutation and an
independent column permutation on ordered output pairs. The relative-action
test allows ANY such four product permutations and an arbitrary static chart;
it does not guess a specific cipher recipe, input alphabet or numerical key.
Unlike N692--N695, row/column identities need not be the same card set, their
actions need not agree, and diagonal output pairs are allowed. The main68
connected labels must fit in the81-cell class, not the2auxiliary class.

Axis exchange and column actions depending on the current row are outside
this direct-product model. In particular, the result does not cover a general
coordinate-swapping wreath action or row-dependent within-block shuffles.
Old N494's84-cell exclusion used different stronger registered/Caboose ties;
it was inspected but not inherited as an exclusion of this81+2 model.

Same four raw0-based/header-inclusive/half-open equal-input hypotheses:
E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
Sole actual data/corpus.json remains full1036 symbols, all previously exposed.
The equal-input reading of observed isomorphs is hypothetical, and no held-out
or blind prediction, plaintext, history or historical key is supplied.

## Capacity screen and exact chart model

Assuming two labels share a row, forward/inverse map implications saturate an
equivalence relation. A closure class larger than9 makes the initial pair
incompatible in either coordinate. Across2278 initial main-label pairs this
finds99 forbidden pairs. There is no10clique certificate: the search exits
with a valid greedy bound, and an independent proper4coloring confirms no
such clique. This necessary screen alone therefore gives no exclusion.

The planned joint fit uses injective chart codes9r+c, independent bijective
row/column permutations, exact endpoint equations and those99pair inequalities
on each coordinate. First-use row/column naming removes independent global
renaming symmetries; it is lossless because each coordinate's action may be
conjugated separately. There are410variables/729constraints on the actual fit.

ORTools9.15.6755,16workers,seed696,defaults,no hints,120second total budget per
phase. Fresh source696000/696001 recover in6.590/9.441seconds. Actual returns
INFEASIBLE in48.943seconds (48.928native),search starts1.26seconds,reported
667969branches/182636conflicts. Native driver65.112seconds; initial screening
2.755seconds. No timeout or longer unchanged retry is involved.

## Controls and independent audit

All16 fresh sources696000..15 have arbitrary81-cell charts,68visible labels,
primary domains26/28/27 and8fixed+two-step trajectory+another stutter edge.
All same-row/column truth pairs retain capacity<=9 and no source has a false
10clique. Two sources must recover full endpoint charts before actual admission;
they do. Two tiny3x3 joint chart tests recover compatible charts as well.

Eight tiny two-generator3x3 fixtures compare all36initial pairs with explicit
generated-group orbital equivalences. A10cycle+transposition generates a
negative10-label action forcing all45closures to size10, hence a10clique.

Independent standard-library audit uses set-partition image saturation rather
than producer union-find, recomputes39059closure-pair cases, explicitly checks
the tiny generated-group equivalences, all16known charts/actions, the negative
certificate, raw actual map edges, four returned native charts, first-use
gauges and hashes. It independently constructs the actual forbidden graph's
4coloring. Audit PASS; independent_unsat_proof=false. It does not turn the
native actual status into a certificate.

Result SHA-256: `f6a2998ae0dfc9af40020161143f6408a2bb6772fa148aba51854ed14f1325b3`.
Screen SHA-256: `e9d56deeae928f4507ec7f60844b14114ac9d3f36b9877e93615496123c160fd`.
Auditor SHA-256: `bfa974733c0b8514ae59111c80eaef6b5498079a283cb96c8402f9b60b3b0a38`.
Actual model text SHA-256: `94c7c68b6f0f800ff79b70ef89321e8861bdc39cc4413daf23ae9eee9e93f1e0`.
Exact input/corpus/plan/source/producer/fit hashes are in screen.json/result.json;
every returned chart+action key and native log/model has its own hash.
Commands: run.py (standard library), fit.py (pinnedORTools), audit.py
(standard library), all Python -B through uv.

The native obstruction persists after dropping the shared-card restriction.
That narrows this construction route; it does not establish any equality
policy as true or false, rule out dependent coordinate moves, or solve the Eyes.
