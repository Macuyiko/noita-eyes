# N678: finite intersections restrict choices, not whole affine cases

All6804 intersection branches complete:3134 certified line-capacity
contradictions and3670 terminal necessary-consistency cases. No UNKNOWN or
unstarted cases. Every84 axis/extra case retains7..48 intersection pairs;
none is excluded for orders4/8. Combined with72 N677 shear cases,240 typed
cases and all23 exceptional pairs remain possible. No coordinate embedding,
cipher/key/plaintext or whole-family exclusion.

## New finite-plane condition

For a non-shear stutter(x,y)=(x+b*y,a*y), a!=1. Its displacement direction
(b,a-1) is transverse to the fixed axis y=0. Each of the two observed
displacement trajectories must therefore meet the complete9-label axis at
exactly one labeled point. Previous closure did not select these intersections.
This is an existence consequence of the hypothesized finite plane, not an
observed symbol correspondence.

For each of84 surviving N674 cases, enumerate all9x9 intersection choices,
including equal choices. Add the first chosen point to trajectory seed1 and
the second to seed2; preserve their parallelism. If the chosen points coincide,
the parallel lines must coincide. The complete axis and a known nonfixed
trajectory point prevent axis/trajectory coincidence by nine-point capacity.
Orders4/8 share this same geometric test; they are not independent replications.

Frozen N626 proof closure,20000-record cap per branch;600 seconds for the
batch. All6804 complete in24.044 seconds.3,134 impossible intersection pairs
are excluded with replayable >9-point-line certificates. The3,670 remaining
pairs are necessary cases only; they do not simultaneously realize coordinates
for all lines/maps. Counts are not probabilities or measures of key entropy.

Proofs are stored in target.jsonl.gz (2,739,265 compressed bytes), one indexed
case/pair per line. summary.json gives all84 case counts and the uncompressed
stream hash. The finite product partition is fully checked; no candidate was
selected by plaintext or solver success. No native optimizer or key fit.

## Validation and scope

All62 admissible normal forms and72 off-axis points each are checked:
4464 cases, including576 shear trajectories with no axis intersection and
3888 non-shear trajectories with exactly one. Eight previously exposed N674
coordinate fixtures are reused: four non-shear true intersection pairs preserve
geometry and four shears demonstrate why the rule does not apply there.
These are soundness fixtures, not statistical controls or blind recovery.

Independent audit imports no producer. It rebuilds corpus maps/axis cases,
rederives trajectory components and every seed, independently checks arithmetic
intersection uniqueness, all1522 non-shear control proof records, the complete
6804-case product, every522181 target proof record and exact terminal conditions.
It replays10761 prior shear proof records before combining family counts. PASS.

Same conditional common-conjugate AGL(2,9) grid81 plus separate2 exceptional
positions and four corrected trimmed input/read-head hypotheses. All1036
corpus cells loaded, all information previously exposed; no pristine holdout.
Raw zero-based/header-inclusive/half-open windows use offsets1..L-1:
E2[39:71]~E2[74:106], E4[57:90]~E5[58:91], E4[68:102]~W4[71:105],
E1[33:50]~W1[33:50]. Equal words/heads and affine geometry remain hypotheses.
No extension to broader AGL(4,3), semilinear or GAK/XGAK classes is justified.

Revisit needs additional joint-coordinate information, such as the F3 affine
dependency structure of the eight fixed points inside a nine-point line, or a
materially different embedding method. More identical line closure adds nothing
to the completed intersection branches.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Receipt:2a3726067b7da9d2b3eeaf7e34b80964452f9edeee4004b29d291c68e6d948f4
- Audit code:4242fc65303ced29bf7317b123dbe151ebe3c75583fd633b5f696b8b2ee113f7

Receipt pins corpus/frozen helpers/prior cases and controls, plan/producer,
primitive checks/new controls/proof stream/summary. Reproduce:

```text
uv run --no-project python -B experiments/affine_axis_intersections/audit.py
```
