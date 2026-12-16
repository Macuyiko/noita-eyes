# N692: calibrated joint chart rejects actual model natively

Both fresh controls recovered complete68-label endpoint charts without supplied
truth:2.440 and1.940seconds. The actual model returned native INFEASIBLE in
20.294seconds (20.279native), with444383branches and110314conflicts. Search
started at0.86seconds,16workers,seed692,no hints. This was not a presolve timeout.

The independent audit passes input/source/tiny oracle/positive chart replay
checks. It does NOT provide an independent full-size UNSAT certificate. Per
the frozen plan this is a calibrated native rejection, pending independently
checked infeasibility, rather than a certified representation exclusion.

## Scope

The68 connected main labels inject into72 distinct ordered pairs on9 cards.
The same card permutation acts on both endpoints. Three maps are arbitrary S9
permutations; the stutter has canonical type1^6+3,1^5+4,1^4+2+3 or1^4+5,
selected jointly with the chart. N690 established these four necessary types.
Global card renaming allows canonical representatives without losing charts.
Global coordinate swap permits ordering the endpoints of one fixed label.
These two gauges are compatible; no first-pair0/1 gauge was added.

The241-variable/326-constraint model uses distinct packed chart codes,
unequal endpoints, bijective primary permutations, table-selected canonical
stutter and element endpoint equations. No arbitrary N691 reversal witness
is frozen. Shared reversal, row/column relations and all card incidences hold
implicitly. This tests a broader representation than a specific pivot recipe.

Same four corrected trimmed equal-input hypotheses as N690/N691:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
Coordinates are zero-based/header-inclusive/half-open. Full1036-symbol
data/corpus.json is unchanged; main component domains are26/28/27/11. Equal
input interpretations remain hypotheses. No language, plaintext alphabet,
numeric chart or historical mechanism is established. No complete83-symbol
encoding/auxiliary action/history is inferred from a68-label witness.

## Calibration and verification

Sources692000/692001 were generated before fits, with random72-label ordered
charts,68visible labels, random primary S9 maps and3-/4-cycle stutters. Each
has8fixed labels, a two-edge trajectory and another disjoint stutter edge.
No repair/resampling, truth hints or supplied type. Both returned charts and
all four actions replay every input relation exactly. Compatibility recovery
does not identify the planted key uniquely or recover a plaintext.

All8 tiny cases match independent full720-chart oracles (5760assignments):
4positive,4full single-transposition negatives. Small canonical conjugacy and
coordinate-swap truth normalization pass. Standard-library audit independently
regenerates source RNG choices, replays known and recovered charts, reconstructs
raw maps/main connectivity, checks native logs/status/worker flags and hashes.
Total run24.981seconds. No masks/holdouts: all actual data were preexposed.

A setup-only error called an unavailable proto serialization method before
any native solve. It was replaced with hashing UTF-8 proto text, then the
unchanged model/source/limits were run. No fitted result informed this fix.

Result SHA-256: `33f6905143d13eb9b5912531a0122ba960972144cbf34b6343cfeecf26aa1bfe`.
Auditor SHA-256: `f9e4a13c18a1d76e23e4349af15db83f269b452ae442bae4f49d5b314407bd33`.
Actual model text SHA-256: `dfb2c4d378d3a45c2fc3c280edfc03c3bca5f9e7055fb0c65ddad85c8771cc04`.
Actual log SHA-256: `820b6e17da929ce4953c0144709278b4ee6448a27bc928d083262f0878c4dce4`.
Exact corpus/plan/producer/source hashes are in result.json; every fit records
model/log hashes, size and native phase counters. audit.json explicitly records
independent_unsat_proof=false. Commands: run.py with ortools9.15.6755, then
audit.py with standard-library Python, both -B through uv.

The next justified step is checking infeasibility independently or obtaining
a proof certificate. Increasing this already terminal native search's budget
does not help. Even a certified rejection would remain conditional on these
four equal-input hypotheses and this ordered-pair representation; it would
not exclude general XGAK or prove the passages have different plaintext.
