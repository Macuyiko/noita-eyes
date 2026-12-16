# N677: twelve shear cases excluded by axis/displacement direction

Twelve additional ORDER-THREE cases have independently checked line-capacity
contradictions.72 shear cases remain. All84 prior axis/extra cases survive the
order4/8 direction-inequality test. Thus240 of the prior252 typed cases remain
necessary-consistent, all23 exceptional pairs still possible. No affine
embedding, cipher key, plaintext or family exclusion.

Conditional deduction: if the stutter is an affine F9^2 shear under the four
trimmed input/read-head hypotheses, it cannot fix symbol labels
3,4,7,10,31,34,40,41,55,66,75,78. These twelve are additional to N674's six
nonfixed labels, which applied to every surviving stutter order. This is not
an observed ciphertext mapping or a plaintext claim.

## New geometric condition

In normalized coordinates stutter(x,y)=(x+b*y,a*y), fixed axis direction(1,0),
displacement direction(b,a-1). Order3 has a=1,b!=0, making displacement parallel
to the fixed axis. Orders4/8 have a!=1, so the directions differ. Exhaustive
classification of62 admissible parameters yields8 order3,18 order4 and36
order8 matrices, verified independently on their full81-point permutations.

N626 equated displacement trajectories with each other, not with the fixed
axis; N675 added the order3 edge20->51 but not axis parallelism. This test adds
that new equality in order3. It is not another iteration on unchanged seeds.

Each of N674's84 surviving axis/extra cases is tested. For order3, complete
the known3-cycle, add initial axis/trajectory direction equality, then run the
frozen N626 line/parallel proof engine with20000-record cap. All84 complete:
12 >9-point line contradictions and72 exact fixed points. Every rejection has
exceptional pair{14,48} and ninth-axis label among the twelve listed above.
For that pair the order3 ninth-point choices reduce62->50. Other22 complete-axis
cases remain. No extra pair is excluded.

For orders4/8 geometry is unchanged, so reuse each N674 proof and check whether
it forces axis=displacement, contrary to the new required inequality. None does.
NO_FORCED_EQUALITY is not a proof that the directions are distinct in a common
embedding. Both orders share this same necessary test; they are not independent
replications. No stronger coordinate/incidence claim follows.

Actual batch0.332 seconds versus600-second cap; no UNKNOWN/unstarted cases.
No optimizer, language selection, chart fit, forecast or untouched split.

## Checks and scope

Eight previously exposed N674 coordinate fixtures are checked at their true
order class with the same proof cap. Independent audit verifies all underlying
partial maps are affine, the new parallel/nonparallel fact directly in known
geometry, and2685 control proof records. These are soundness fixtures, not
fresh statistical controls or cipher recovery.

Audit imports no producer. It rederives all raw maps, checks the order3 forced
edges and seeds, independently tracks equivalence classes, replays10761 new
proof records and8525 reused ones, verifies terminal conditions, and checks
the twelve conditional nonfixed labels across all surviving shear cases. PASS.

All1036 corpus cells loaded; common-conjugate AGL(2,9) on81 plus separate2
positions, four corrected trimmed hypotheses exactly as N674. Raw zero-based/
header-inclusive/half-open windows use offsets1..L-1: E2[39:71]~E2[74:106],
E4[57:90]~E5[58:91], E4[68:102]~W4[71:105], E1[33:50]~W1[33:50].
All target data previously exposed. No transfer to arbitrary AGL(4,3),
semilinear or general GAK/XGAK actions is justified.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Receipt:5d27300b65343525b7697593df45baa5570681b056fd69793b8aaec310a3b2f3
- Audit code:6c3e959cbba3a774a43fda99b04748133f5fd7c43aa9af5a9a74056da6c3df92

Receipt pins corpus/frozen period and geometry helpers/prior controls and
case proofs/plan/producer/classification/new controls and target proofs.
Reproduce:

```text
uv run --no-project python -B experiments/affine_axis_direction/audit.py
```
