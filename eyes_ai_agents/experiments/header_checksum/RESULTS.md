# First-cell linear rolling checksum: exact scoped rejection

The first six panels contradict every member of the frozen numerical family

header = A*H_r(body) + B*r^len(body) + C*len(body) + D mod83,

where H starts at0 and updates H<-r*H+x, with ALL83 choices of r and ALL
coefficients A,B,C,D in F83. Body is canonical full[1:n), including the shared
[66,5] opening. For every r, exact linear elimination supplies a combination of
the six training equations with zero coefficient vector and nonzero header
residual. Therefore no parameter choice in this family fits all nine panels.
No actual candidate reaches the frozen final-three-panel evaluation.

This includes sums and first-order mod83 affine rolling-state checksums with
arbitrary initialization, input scale, per-step constant and final affine
conversion; the length term makes the tested family more permissive. For r!=1,
the per-step constant sums to a multiple of (r^n-1); for r=1 it is a length term.
r=0 is included too. No arbitrary label permutation is fitted as an extra key.

The eight planted header sets each have exactly one compatible r; its frozen
free-zero coefficient representative predicts all3 evaluation headers. Degenerate
coefficients at r=0/1 need not be uniquely recoverable. Plants use the unchanged
actual bodies with synthetic headers, not discovered Noita headers or plaintext.
All8 global-relabel controls also have83 training contradictions. Their failure
does not create a target-specific signal or statistical significance.

Independent audit uses explicit power sums instead of the fitter's Horner loop
and checks every linear-combination certificate or witness. Across8plants plus
actual+8controls it checks1411 root records:1403 contradictions,8 witnesses and
24 evaluation predictions. No solver timeout/UNKNOWN or hidden retry occurred.
audit.json binds result.json and the separate audit implementation; the result
records exact corpus/code/plan and control/plant-key hashes. All1036 actual cells
loaded; header9/body1027. Everything was previously exposed, so the split is
retrospective, not blind discovery.

Scope: ONLY the displayed mod83 numerical rolling-checksum family with the
explicit first-cell/body framing. This does not exclude CRC32/XOR/nonlinear
hashes, other moduli, checksum of unknown plaintext, unknown symbol order,
first-cell metadata/IV/key roles, or all checksum interpretations. It supplies
no affirmative explanation of the first cell and no plaintext or solution.
No additional hash algorithms or alternative framings were appended afterward.

Commands:
uv.exe run --no-project python -B experiments/header_checksum/checksums.py
uv.exe run --no-project python -B experiments/header_checksum/audit.py
