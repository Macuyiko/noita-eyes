# Anonymous liveness pooling is exact but fails the29-card recovery gate

N851: no key, no reserve prediction, no actual or83-card fit. A flow-specific
liveness reduction preserves full physical starting-key feasibility but loses
useful solver strength on the first exposed29-card control. The successful
dense N849 model remains unchanged and remains the preferred formulation.

N835 already removed future-dead position variables; this does not claim
liveness as a new idea. The new adaptation represents future-live labels
individually and every other occupied slot by one anonymous pool row.

## Exact model

At each prefix state, live labels are the union of all possible remaining
output labels on its descendant paths. Root retains all p labels to encode
a complete initial key. Live occupancy rows sum1; pool occupancy sums to
the number of untracked cards; each slot column sums1. Every cell is binary.

For output c, the parent c row fixes the read head. The passive-partner
groups are child-live non-c labels, plus the parent pool and all dropped
non-c labels combined. Their flows sum to head mass and cannot exceed the
corresponding occupancy at head+D. Each surviving label follows the exact
swap/right-rotation; child pool occupies the complementary slots.

A physical execution supplies this grouped flow. Conversely, given a root
permutation, c fixes the head and exactly one group occupies its partner
slot; surviving identities therefore evolve physically. Induction along
every branch preserves the visible positions of the conceptual complete
deck. Dropped identities cannot be read later in that subtree. Thus pooling
does not admit extra integer root keys or discard valid ones, despite changing
the fractional relaxation and local presolve propagation.

## Exhaustive calibration before the large call

All5280 starting permutations on two p5 cases and one p7 case agree with
independent physical replay.4464 roots contradict existing read-window bounds
directly;816 remaining fixed-root LP calls agree exactly (positive cases each
have one feasible key, adjacent-double negative none). All returned values
are integral and every feasible vector independently satisfies the grouped
occupancy/flow equations. An additional literal-array audit independently
re-enumerates all5280 roots. Branch-specific dropped non-c labels are exercised.

The first harness incorrectly replaced, rather than intersected, read bounds
when pinning roots. It admitted one illegal root. That failed harness and its
exception are retained; the corrected complete enumeration was performed
BEFORE the unknown29-card call. This was a test-harness error, not a model
change or a counted cipher result.

##29-card result

Same immutable N848/N849 source848000, p29/D12/rightS2/K14, common reset,
261 training/87 reserved, no PT ties/hints/language/warm starts. Both source
fixtures are unchanged; source1 remains UNRUN under the frozen failed gate.

| Representation | Variables | Native result on source848000 |
|---|---:|---|
| Dense N849 | 322654 binary | Exact key,87/87 reserve in108.761s |
| Pooled N851 | 228314 binary | No key, time limit at161.840s |

The pooled version has155962 occupancy variables,72352 partner-flow variables,
164153 equalities and72352 inequalities. Variable count drops29.2%, but that
is not a recovery improvement. Presolve leaves69601 rows,82004 binary columns,
663614 nonzeros at roughly64s, then root relaxation performs23490 LP iterations
with no incumbent or completed branch nodes before the limit.

SciPy1.16.3/HiGHS1.8.0, zero objective, presolve on, threads16/parallel=True,
same nominal120s native budget as N849. That limit is soft: measured native
161.840s, internal161.47s, external163.101s;180s process guard unused. Overrun
is explicit. Child exits0 normally, no memory guard or OOM. No16-active-core,
parallel speedup, statistical null or general solver-ranking claim.

The known source flow was independently checked with zero residual BEFORE
fitting and never supplied to the worker. The returned unknown primal/key
does not exist. No conditional numerical solver result is an exclusion.

## Corrected process identity and audit

Direct base-interpreter launch is checked before fitting: Popen PID equals
the PID printed inside the actual child, with matching SciPy1.16.3 and
NumPy2.5.5. Since managed Windows base Python initially ignored PYTHONPATH,
the first probe failed before any fit; the successful bootstrap explicitly
transfers the parent's resolved sys.path. Initial probe code/error retained.

This avoids N850's uv-launcher-only monitoring. Resources and180s external
guard follow the actual worker handle from start; native PID25596 has163
resource samples. No native PID guessing, orphaning or supplementary late
watcher is required. Requested16 threads are not assumed active from PID
identity. Probe and unknown worker use the same direct-launch function.

Independent audit PASS: all5280 root permutations, full physical sources,
immutable control bytes, future suffix unions, known flow, sanitized request,
pre-fit audit timing, actual interpreter identity, every source/model/hash,
native/terminal status and resource records. Root/input/model/control hashes
are pinned in result.json/audit.json; no actual source is inferred from names.

The compression is mathematically useful but does not clear this recovery
gate. It is not permission for another83-card or actual fit. Keeping individual
dead-card histories in the dense formulation supplied more effective presolve
constraints on this instance. This result motivates retaining those identities
when investigating solver/presolve improvements, not extending the same clock.

All1036 sole actual corpus cells were loaded/hash-checked, never fitted or
replaced by these benchmarks. Coordinates zero-based/header-inclusive/half-open;
benchmark87-cell training prefixes and29-cell reserves explicit. All source
keys/data were already exposed; this is diagnostic reuse, not blind historical
prediction. No mechanism, language, plaintext or Noita key claim.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_pooled_flow/preflight.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_pooled_flow/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_pooled_flow/check.py
```

Sole actual corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
