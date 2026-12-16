# Exactly37input cards cannot form the required circle in this model

The user is right that37is a plausible alphabet size. This test treats it as
a live candidate and asks whether it can be realized by the particular N255
constant-shift moving-circle cipher. The independently checked answer is no,
for both first-cell framings. Combined with N255, this model needs at least38
input cards. Larger alphabets, including the declared41case, remain open.
This is not a statement that Noita's alphabet has38characters or that the
moving-alphabet family is excluded.

## Exact independent obstruction

N255's minimum assignment cost atlambda2is157=83+2*37. Any true key with
at most37input cards therefore has exactly37selfloops/input cards and one
46hole cycle, and every selected edge must be tight under the certified dual.
Vertices14and68have non-tight diagonals and MUST be holes.

Remove vertex38from the tight offdiagonal graph. Then:
- vertex14cannot reach68;
- vertex68cannot reach14 (its reachable set is only18,57,68).

The saved reachable sets contain their starts, omit the other forced vertex,
and are closed under every outgoing edge except to removed38. This directly
certifies both path absences. Any simple directed cycle containing14and68
would have a14-to68path and a68-to14path. Both would need38, requiring that
vertex twice. That is impossible in one circle. The same certificate works
in both framings. No source language, guessed plaintext, or actual key needed.

## What the other checks did and did not establish

N256's connectivity check genuinely passed: one large SCC exists. Strong
connectivity was insufficient; its UNKNOWN result is preserved unchanged.

The CP-SAT circuit jobs returnedINFEASIBLE in presolve for both actual cases,
with0branches/0conflicts. That native status was NOT accepted as a proof.
All children exited0and were reaped, with no timeout or abandoned process.

After those native results, two separately documented audit attempts ran:
1. Tight cycle-cover matching found minimum hole counts22and23. These do NOT
   exclude46holes; this failed proof attempt is retained, not rewritten.
2. The frozen one-vertex-cut certificate search found removed38/forced14,68.
   This supplies the independent exclusion above. Both audit plans are
   explicitly post-native, not blind predictions or original preregistration.

The source/model/cap/arcs never changed. No new solver seed, candidate circle,
input alphabet or state rule was selected after failure. There was no actual
geometric witness, so no input-label placement, full cipher decoding or
reserved-cell forecast was attempted. All348reserve cells remain unused.

## Validation and reproducibility

Before actual: two6vertex matrix fixtures and one83vertex supplied46cycle+
37selfloops fixture pass the same circuit procedure. These test circuit
encoding, not unknown physical83-card key recovery. The negative fixture is
independently impossible; positive selected cycles are validated directly.
One-cycle and bowtie fixtures validate the later cut-certificate procedure.

Independent checker verifies allowed arcs/cardinality/cycles/matrix costs,
terminal native job receipts and runtime version9.14.6206, all post-native
cycle-cover primal/dual inequalities, and the CLOSEDSETS of the actual cut
certificate. It does not rely on CP-SAT's status to establish exclusion. All
current inputs/protocols/code/worker/receipts/source dependencies are hashbound.
AuditPASS. Native model proto hashes are process receipts, not solver proofs.

Model unchanged:83unique cards, fixed unknown input set, same initial circle
per panel, emit clockwise neighbour of input card then swap adjacent cards;
all fixed nonzero shifts are equivalent under arbitrary circle order. No
periodic/front-card shift, IV update, homophonic input selection, extra cards
or independent reset keys included. First cell either ordinary(h0)or external
metadata/bodyreset(h1). Full1036sole corpus loaded; frozen688/679prefix cells
used, no truncation substitution. Coordinates0based/headerinclusive/halfopen;
all target data already exposed, no statistical p-value or blind forecast.

Commands:
```
uv.exe run --no-project --with ortools==9.14.6206 python -X utf8 -B experiments/transpose_cycle37/run.py
uv.exe run --no-project python -X utf8 -B experiments/transpose_cycle37/extract_certificate.py
uv.exe run --no-project python -X utf8 -B experiments/transpose_cycle37/extract_cut.py
uv.exe run --no-project python -X utf8 -B experiments/transpose_cycle37/check.py
```
Exact input, native job, code, protocol and certificate hashes in audit.json.
No actual partial key was constructed. No plaintext, language or historical
mechanism identified; the puzzle remains unsolved.
