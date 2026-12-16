# A fixed-output contradiction for uniformly equivariant last-output clocks

**Conditional family exclusion, not a solution:** a cipher whose complete
post-output state is determined by the last output cannot realize H3 and H5
as genuine global equivariant relabelings. More states, a larger input alphabet
or additional possible output symbols do not repair this particular conflict.
Genuine hidden memory or a different interpretation of the passages remains open.

## The short certificate

Call the H3 partial map A and the H5 partial map B. Four raw pairs imply their
composite F=A composed_with B fixes79 but moves13 to31:

| Raw map edge | Source cell | Target cell |
|---|---|---|
| A(77)=79 | E4[87] | W4[90] |
| B(79)=77 | W1[56] | E2[61] |
| B(13)=63 | W1[46] | E2[51] |
| A(63)=31 | E4[80] | W4[83] |

Thus F(79)=79 and F(13)=31. Separately, literal ciphertext transitions give
79->6 at W4[90:92) and6->13 at E2[45:47).

If an equivariant relabeling fixes79 and the whole state after79 is h(79), it
fixes that state. Determinism then forces the next output6 to be fixed and the
new complete state h(6) to be fixed. The input witnessing6->13 forces13 to be
fixed as well. This contradicts F(13)=31. The two transition witnesses may be
concatenated precisely because the alleged complete state after6 is always h(6).
They are reachability witnesses, not equal-plaintext claims.

All four map edges survive trimming one cell from the start of each passage.
No H1, H2/E4-E5, stutter, language, input-alphabet cap, common reset, exact83-label
carrier or universal no-double premise is needed for this local certificate.

## What 'global equivariant' means here

The output relabeling phi must accompany a state bijection psi such that:

```
E(psi(state), input) = phi(E(state,input))
D(psi(state), input) = psi(D(state,input))
psi(h(output))       = h(phi(output))
```

These must hold for possible continuations, not just one fitted observed window.
A and B must be such genuine actions; their composition then is one too.
Observed ciphertext isomorphs alone establish neither equal input words nor
these global actions. Do not read this as a general GAK/XGAK exclusion.

For a finite minimal strongly connected machine, one fixed output bijection
relating **every possible input word** from each pair of initial states is
sufficient to derive these automorphisms. THEOREM.md proves that reduction and
the output-fibre argument. This all-word uniformity is a model premise; we do
not assert its equivalence to every definition of 'perfectly isomorphic'.

Under explicitly assumed global actions, the observed two-step path makes the
fixed-output contradiction local: it does not need machine-wide connectivity,
minimality, finite state count or alphabet closure. Under the finite all-state
uniform formulation, those hypotheses are used to derive the global actions.

## Relation to the prime-carrier route

The investigation began with an exact83-output theorem: uniform equivariance
and complete output-determined state force equal state fibres, so state count
divides83. The nontrivial branch has83 states and cyclic input transitions,
contradicted by the older H3/H5 noncommutation certificate. That theorem is
retained with a full proof.

During analysis, the stronger fixed-output lemma removed the prime-carrier
requirement. This is an analytical scope extension using the same mechanism
premises, not a fitted-model change or a new independent ciphertext signal.
The old four-edge noncommutation is replayed too, but the final certificate
uses a fixed-and-moved composite and a literal continuation path.

N799/N800 remain valid lower bounds for general output-determined clocks without
uniform equivariance. The new result closes the equivariant subclass instead
of extending that state-count/capacity sweep. It does not convert a seven-color
assignment or a necessary readout witness into a key.

## Validation and boundary constructions

Two independent exact finite-machine classifiers agree on all8444 complete
small output-clock machines in three fixed parameter sets. They use different
minimality algorithms and different uniformity tests: product-state mapping
propagation versus enumeration of output permutations with a greatest invariant
state-pair relation. Among1728 used/connected/minimal cases,120 are uniform;
all satisfy the divisibility and fixed-output lemmas. Finite enumeration checks
implementation consistency; the universal result follows from the proof.

Four explicit known constructions have independently checked strong connectivity,
minimality, local selector decoding, no output doubles, transition tables and
stated automorphisms:

| Construction | States | Outputs | Inputs | Purpose |
|---|---:|---:|---:|---|
| Cyclic prime clock |83|83|3|Positive model/theorem control |
| Nonabelian dihedral clock |12|84|37|Escapes prime reduction, but not the final data obstruction |
| Nonuniform prime clock |3|5|2|Shows complete-output state alone does not imply uniformity |
| Three-card hidden deck |6|3|2|Uniform, locally decodable counterexample once genuine memory is allowed |

The hidden deck can fix an output label while changing other outputs; two
different post-output states share each label. That is exactly the memory the
clock premise removes. The84-label example is not an Eyes fit and is not a
rescue of the fixed-output contradiction. The nonuniform5-label example gives
different repetition patterns for input word[0,1,0,0] from two states, explicitly
failing the uniform premise. All fixture keys are hash-recorded.

Producer and independent auditor exit0, under one second each, no unknown-key
solver or timeout. No target split, prediction, p-value, language, key or plaintext
recovery is claimed. The analytical proof and boundary constructions are the
result. No unchanged clock-size sweep is warranted for this equivariant model.

Sole actual data/corpus.json, all1036 symbols loaded. Coordinates zero-based,
header-inclusive, half-open. H3 is E4[68:102)~W4[71:105), H5 W1[29:57)~E2[34:62),
with one-cell-trimmed versions separately audited. All data were exposed.
Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Input/code/fixture-key/proof-text hashes are in result.json/audit.json.

Audit:
`uv.exe run --no-project python -B experiments/homogeneous_output_clock/check.py`.
Proof: THEOREM.md. No old-workspace executable dependency.
