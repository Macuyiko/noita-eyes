# Affine binary-cube flags: finite necessary geometry test

Model: 84 positions are flags (L,P), where L is a two-point line in a
four-point affine plane P of F2^3. There are 28 lines and three planes per
line. AGL(3,2) acts on these flags. One flag holds a blank, the other 83
hold the output tiles. The frame g is right-multiplied by a fixed affine
map T_i for input i; read the tile at g*T_i(base), swap it with the blank
at g(base), then set g <- g*T_i. Distinct command readheads permit unique
decoding. These semantics and a common initial tile chart are hypotheses.

Primary question: can the three old trimmed equal-input word hypotheses
E2[40:71)=E2[75:106), E4[58:90)=E5[59:91), and
E4[69:102)=W4[72:105) admit constant relative affine frames on one
injective 84-flag chart? Test raw offsets 0/1/2 separately, all 1036
corpus cells loaded. Payload positions are raw-offset. No assumption that
the three relative frames commute. No input alphabet, language, or key fit.

Falsifier: an individual partial map cannot extend to any flag action,
or their simultaneous chart cannot embed in any triple of affine actions.
Compatibility proves only necessary geometry, not a physical key.
First enumerate all 1344 affine maps directly and their cycle signatures;
check individual partial maps by exact path-to-cycle packing. Before a
joint search, record an additional frozen implementation/budget if needed.

Calibration: restrict known affine flag permutations to the same domain
patterns as each actual partial map, conjugating by a fixed seeded chart.
Use the same exact extension test, all 1344 maps per pattern. Also exhaust
all partial injections on <=4 points against explicit permutations to
check the generic packing criterion, including negatives. No fitted null
distribution, p-value, or independent-replication claim.

Budget: finite group enumeration plus packing checks, 120 seconds outer
guard; stop on implementation disagreement. No solver/seed sweeps. Record
full input/code/result hashes. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data and old word hypotheses were previously exposed. There
is no blind evaluation or withheld historical prediction in this test.
