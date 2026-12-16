# N695: smaller repair witness; minimum remains unresolved

The actual ten-minute optimization ends FEASIBLE with19 failed distinct entries
of the28-entry E4/E5 map. The other three maps remain exact. Those19 entries
occur at21of32 aligned positions. This improves N694's arbitrary27-entry
repair but does not demonstrate a one- or two-entry repair.

Native lower bound1, upper bound19. The upper bound is independently verified
by replaying the returned chart and actions. The native lower bound and
optimality are NOT independently certified. Do not report19 as the minimum,
or infer that a smaller repair is impossible. The three other equal-input
hypotheses remain hypotheses, not established plaintext.

## Frozen optimization

Same68-label arbitrary chart into72 ordered distinct pairs on9 cards as
N692--N694. Three unknown S9 actions and a four-type canonical stutter act on
both endpoints. Maps0/2/3 are hard. For each map1 entry x->y, compute both
endpoint images and reify their equality to chart[y]. One violation bit is
true exactly when either endpoint differs. Minimize the sum of these28 bits.
This objective counts distinct map entries, not individual endpoint failures
or repeated aligned time positions. No language or plaintext score is used.
No recovered chart, reversal, type or objective bound is supplied as a hint.

Actual raw windows, zero-based/header-inclusive/half-open:
0 E2[40:71)~E2[75:106),1 E4[58:90)~E5[59:91),
2 E4[69:102)~W4[72:105),3 E1[34:50)~W1[34:50).
The sole full1036-symbol corpus is unchanged. All data and earlier results
were exposed; no blind evaluation or unseen prediction. All68 labels remain
in the off-diagonal class even if removing ties would disconnect them.

The381-variable/522-constraint model ran ORTools9.15.6755 with16workers,
seed695,defaults,no hints,600second total phase budget. Actual elapsed600.600
seconds/native600.560,search starts0.87seconds,reported236943branches and
51089conflicts. Incumbent failure counts26,25,24,23,22,21,20,19; last improvement
at343.41seconds. Final bound1. Total driver606.542seconds under650second plan.
This is optimization timeout with a feasible witness, not exclusion.

## Calibration and audit

Eight tiny3-card/6-label fixtures exhaust all720 endpoint charts and6card
actions:4uncorrupted minima0,4bijective output-transposition damages minima2.
All native OPTIMAL results equal independent oracle minima. Both exposed
full-size controls recover0-error charts in2.241/3.297seconds with the same
16worker/600second setting. Their global minima0 are independently established
by known zero-error charts and the nonnegative objective, without truth hints.

Independent standard-library audit repeats5760tiny chart cases, replays all48
recorded incumbent charts/actions and exact violation counts, checks all hard
maps, source truths, raw actual maps, repeated-position conversion, model/key/
log hashes and worker flags. Audit PASS. The actual failed aligned pairs are
stored explicitly in result.json/audit.json as(E4 raw index,E5 raw index).

Auditor hash handling was corrected after JSON load: writer keys are integers
sorted numerically before JSON serialization, so auditor converts label keys
back to integers before hashing. No producer, model or native result changed.

- Result SHA-256: `b8bbfc44eeee2a4d211a3345680735c4ea2954e1c6a5c2dae2e38d948c998fe0`.
- Auditor SHA-256: `4aea78b419ede10fccb465e69895b3c070752ebbcf63494c60f1dae13bb68789`.
- Actual chart+actions SHA-256: `fd6a13a4983736b0e44e6489fb95f2a4891bd0815a6ccc6fe161f8de24bca53f`.
- Actual model text SHA-256: `5b059f6791463f1e0e823df37adbc28cde153d1af0fa4b624c62a90124340267`.

Exact corpus/plan/producer/source/prior receipt hashes are in result.json;
every native fit records its log and model hash. audit.json explicitly marks
independently_verified_fullsize_lower_bound=false. Run run.py with pinned
ORTools9.15.6755 through uv/Python -B; then standard-library audit.py.

No intended static encoding, full cipher history, key, language or plaintext
has been recovered. The remaining1..19 native gap cannot decide which policy
to trust. Further work needs a materially stronger inference or concrete
mechanism, not an unchanged longer optimization or presenting this witness
as a nearly solved puzzle.
