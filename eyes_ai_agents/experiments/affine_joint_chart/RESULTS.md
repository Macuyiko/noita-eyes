# N676: joint-chart inference fails its blind source gate

Blind synthetic source UNKNOWN at600.939 total/600.858 native seconds, zero
charts. Actual native fit was not admitted. The joint AGL(2,9) chart question
for the Eyes remains unresolved; no embedding, cipher key, plaintext or exclusion.

Unlike per-word cycle completion, this model requires all four partial maps
to act affinely on ONE permutation chart of83 labels onto81 grid points and
two exceptional positions. Three unknown invertible affine maps plus explicit
extra actions; stutter fixes the grid line and both extras. Field operations
use exact F9 tables. Extra pairs preserve every known partial edge and are
unordered up to a sorted-extra coordinate gauge.

Coordinate gauge picks two observed fixed labels in a >2-label component and
a moved three-point-chain start there, sends them to(0,0),(1,0),(0,1).
Stutter becomes(x,y)->(x+b*y,a*y). Identity and a=2 are excluded by the moved
chain. Frobenius maps(a,b) to(a^3,b^3), fixes the gauge anchors and conjugates
the affine action to another such action.62 parameter pairs reduce to32
representatives; no physical numeric chart or plaintext crib was imposed.

CP-SAT9.15.6755,16 workers,seed676,no hints,first witness,600 nominal total
seconds. Blind model1210 variables/1586 constraints; presolved roughly53k
Booleans. Parallel search starts at2.45 native seconds,3033389 branches and
563311 conflicts at terminal UNKNOWN. This is overwhelmingly a search run,
not a presolve-only timeout. Native model hash is recorded below.

Fresh source676000 has a random83-label chart and three random affine maps;
primary partial domains26/29/27 equal the actual counts. Stutter supplies ten
fixed labels and three moved edges. It is a relative-map embedding fixture,
NOT a full cipher plant. Its largest component65 differs from the actual68;
counts do not make its graph identical or imply comparative difficulty.
No chart/topology repair or resampling. All target data was already exposed.

A separate fully chart-pinned encoding diagnostic found its expected valid
embedding in0.153 seconds/10-second budget. A new model/solver then ran the
blind600-second fit with fixed_chart=None and no solution hints. The pinned
diagnostic is feasibility only; it is NOT source recovery and does not rescue
the failed gate. No forecast was registered: the proposed target claim was
existential joint compatibility, not identification or decryption.

Eight F3^2+2 tiny cases include four positives and four non-affine transposition
negatives. Independent complete enumeration of720 gauge-normalized charts per
case (5760 total) agrees with native feasibility. Audit independently checks
field/Frobenius gauge coverage, source RNG/full actions/partial sampling,
normalization, pinned witness, logs/corpus extraction and failed admission.
PASS. The pinned source chart and matrices directly replay all supplied edges.

Actual input retains all1036 corpus cells. Four corrected trimmed windows use
offsets1..L-1 only: E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50]. Raw zero-based/header-inclusive/
half-open; shared input/read-head words remain hypotheses. No field/language/
alphabet/key-order search or pristine holdout. No other heavy jobs ran.

Revisit needs structurally different inference/branching or stronger proved
constraints; do not retry unchanged time/seed or use UNKNOWN as group exclusion.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Source partial maps:f9a0ac47edccd169af20f8fb1330720c97151977b8f6bea65d66196084ae2cd0
- Source chart:43acfd2c5537e049c414d750424d6715ac102a01e371360ea21016a89c67ece9
- Blind model:7ef6bd64fe5e007c133cfd9dc1ad4cdd5cddeccd200506a26cc2785d1f0ea2bc
- Receipt:a49482cf9e6924728cc4a5f06fc0fb66ada3ea915c12757b08d007abcd13cfe2
- Audit code:eabf7592b3642a1d2357db9f5f1e856a6a47a675f024ed86d3d34612578ff50a

Receipt pins corpus/plan/producer/preflight/source/normalized chart/pinned and
blind records/all logs. Standard-library audit:

```text
uv run --no-project python -B experiments/affine_joint_chart/audit.py
```
