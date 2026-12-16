# Larger fields do not rescue a closed83-symbol scalar-affine model

**Analytical reduction with a checked finite scope. No plaintext or historical
mechanism.** If all83output symbols are field points and the global affine maps
preserve that set, choosing a larger scalar field cannot evade N791's H1/H3/H5
exclusion. Special markers, projective infinity points or arbitrary extra unseen
output sets change the premises and are not covered.

THEOREM.md gives the proof. Noncommuting affine maps generate a nonzero
translation. A finite invariant83-point set therefore has characteristic83
and is one translation orbit. A coordinate change identifies it with F83;
every affine map preserving it then has coefficients in F83. The previously
independently checked N791enumeration applies, even if the ambient field is
larger or infinite. The observed set is not asserted to be the actual complete
Noita output alphabet; closure is a model assumption.

## Small hidden field-point carriers

The A/Bloop B(A(77))=77and noncommutation force a principal translation orbit.
Their23-label connected component belongs to that orbit. A finite scalar-affine
group's translation subgroup has prime-power size v>=23; the multiplier image
has size h>=2 dividing v-1. The principal orbit has size v and all other orbits
have size vh. A closed carrier containing77must satisfy M=v*(1+k*h).

The necessary arithmetic cases are:

| Field-point carrier M | Pair outcome |
|---:|---|
|83|Possible only with v83,h41or82; N791witness is a positive example|
|84,85,88|No prime-power divisor v>=23|
|86|v43would force h1, contradicting noncommutation|
|87|v29forces h2; nontranslations are involutions, contradicting the two long noncommuting maps|

Thus the pair alone excludes closed field-point carriers84..88. Including H1
also excludes83via N791. This concerns output-carrier points, not input letters
or hidden state counts. Sizes89and above are not decided here.

The infinity caveat is concrete: extending the valid pair A(x)=2x,B(x)=4x+1
onF83by one formal point fixed by both gives an84-point extended action. It is
outside the field-point theorem, and the checker explicitly retains it as a
counterexample against broader wording. A blank board cell or exceptional
marker must not silently be treated as another scalar-field point.

## Verification

carrier_check.py checks the exact raw chains, noncommuting square, fixed-point
loop,23-label component, all integer carrier cases83..88, and the existing
complete83-point pair chart and N791audit hashes. It validates the orbit lemma
on ALLapplicable generator pairs overF3/F5/F7/F9,5544cases, including a genuine
quadratic extension, plus the explicit infinity counterexample. The proof's
universality is analytical, not inferred from these finite examples. Audit PASS.

## Unrestricted symbolic attempt: no accepted all-field certificate

The separately registered90s-per-branch pass produced exact symbolic coordinate
and residual/resultant files for the two normalized affine branches. Controls
replacing H1withBproduce zero residuals. Actual branches finish UNRESOLVED,
about1.5/57.7s respectively; neither returns an accepted symbolic contradiction.
The large factor/resultant lists have NOT received the full independent
Sylvester/provenance audit required for a symbolic proof. They are retained as
scratch evidence, not used by the finite-closed-carrier theorem or credited as
an exclusion of arbitrary unseen points. Extra informal modular probes did not
establish a field-extension witness and are not used for any result or key.

All1036solecorpus cells loaded, with only named map constraints; raw coordinates
zero-based/header-inclusive/half-open. No H2/stutter, language, input alphabet
cap, plaintext identification, untouched split or statistical significance.
Exact dependencies/code/result hashes are in carrier_audit.json and manifest.json.
Old workspace unused. Reproduce the analytical scope checks with `uv.exe run
--no-project python -B experiments/symbolic_affine/carrier_check.py`.
