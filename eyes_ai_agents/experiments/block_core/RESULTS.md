# N698: native block obstruction already appears in the68-symbol core

The weaker core-only model returns native INFEASIBLE in50.056seconds. It
removes all outside map edges and the separate auxiliary-pair constraint from
N697. Both exposed controls recover valid partitions and complete81-point
lifts. Thus the three outside edges are not the sole cause of the native
nine-block rejection. No independently checked full-size UNSAT certificate
is supplied; this is a calibrated native result, not a certified exclusion.

## Exact localization

Keep the same four core partial maps, domains26/28/27/11, on the connected68
raw labels. Reindex those labels as model vertices0..67 and introduce13
anonymous latent MODELvertices68..80, with no observed edges. Partition all81
model points into9blocks of9; four arbitrary S9quotient actions act on blocks,
with arbitrary bijections inside each source block. This is equivalent to
partitioning the68 observed labels into at most9classes of size<=9: the13
latent vertices can fill the remaining slots without additional observed ties.

The actual1036-symbol data/corpus.json is not replaced by an81symbol fixture.
Raw labels and their model-vertex conversion are explicitly stored, and all
raw maps are recomputed independently from the full corpus. Actual hypotheses:
E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
Coordinates remain raw0-based/header-inclusive/half-open; label-to-model-point
renaming is not a time-coordinate change. Equal-input interpretations remain
hypotheses. All data and reused controls were exposed; no blind prediction.

Omitted edges are map1:50->71 and stutter:14->14,48->48. No other core edge is
removed. There is no small2class, no choice of auxiliary labels, and no outside
completion requirement in the native fit. The planned finite completion test
is therefore UNRUN: its gate required a feasible core partition.

The913-variable/1698-constraint model retains N697's exact capacity/quotient/
first-use gauge implementation, copied into a local small frozen fitter.
Large-block first-use renaming is lossless. ORTools9.15.6755,16workers,defaults,
no hints,120second total per phase. Actual50.056total/50.033native seconds,
search at0.17seconds,reported1237912branches/530078conflicts. No timeout.
Driver58.785seconds. No unchanged longer search was run.

## Calibration, audit and protocol deviation

The two N697 sources are restricted to their largest normal component and
filled with anonymous normal slots up to81. Both recover complete partitions
and81-point actions in4.192/4.388seconds without supplied truth. The known
truth restriction plus remaining normal source slots independently verifies
that the latent completion has exact capacities9. Eight unchanged tiny2x3
fixtures reproduce the exact80partition oracle decisions. Eight81-point
control actions and eight6-point tiny actions replay completely.

Independent standard-library audit reconstructs raw maps/components, model
conversion, source RNG/truth restrictions, all native class counts/gauges/
quotient actions and full lifts, log/worker flags, key and input hashes.
Audit PASS validates these checks, not native UNSAT. The optional finite
completion code was not exercised and is not claimed verified by this run.

Protocol deviation:PLAN specified seed698; the copied fitter retained seed697.
All tiny, control and actual calls used697. This was detected during audit and
is recorded explicitly; no native result was rerun or selected on seed. The
model/fitter/input receipts remain unchanged. Audit reports planned_seed698,
actual_seed697 and seed_protocol_deviation=true. Other worker/budget settings
match the frozen plan.

- Result SHA-256: `79878a3fdc21720263843b35e7b8efa5132a42d21c3af844cad94f475d999951`.
- Auditor SHA-256: `da5e9bf4bcd0a14e30aa1374413b11493fa7c01a77b2b95f451b0bc9434a5fd7`.
- Audit helper SHA-256: `08a301e9753afa086af5ed59490c3d2e2be37b866ce1dc2efd0c77e8f66f4b42`.
- Actual model text SHA-256: `165e36e58b24bf2bd7269650547a906e6f403173ae79defd437e97c54e9904c4`.

Input/corpus/plan/fitter/driver/prior-source hashes are in result.json. Every
returned partition+quotient+lifted-action witness and native log has its own
hash. Commands:run.py with pinnedORTools, then standard-library audit.py,
uv/Python -B. The main puzzle remains unsolved; no plaintext or full cipher
history is inferred. This does not reject other block sizes or generalXGAK.
