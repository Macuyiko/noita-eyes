# N155: hard support-only no-repeat progressive hypothesis excluded

Three full-corpus pairs contradict an83step linear progressive cipher whose
allowed support alone guarantees no adjacent identical outputs for ALLallowed
input pairs. This is an exact scoped exclusion, not a general progressive,
language, plaintext or cipher-family exclusion.

| Panel | First full position | Second full position | Lag | Equal raw value |
|---|---:|---:|---:|---:|
| E3 |20|102|82|47|
| W3 |13|97|84|48|
| W3 |24|108|84|11|

These are ciphertext observations, not plaintext alignments. Positions are
zero-based/header-inclusive. All positions exceed zero, so discarding the first
symbol and resetting body time leaves the contradiction intact. Both regimes
were explicitly checked. All three second positions are outside their prefix
cuts; the prefix alone has no counterexample and remains UNKNOWN. This proof
uses full previously exposed data, including suffixes; it is not a forecast or
independent heldout replication.

The model is c[t]=C[(p[t]+beta+a*t)mod83], where C is any permutation and a is
any nonzero residue. Model-conditional algebra gives:

* Adjacent raw equality occurs exactly when p[t+1]=p[t]-a(mod83).
* Therefore a support S guarantees no adjacent repeats for every allowed code
  pair exactly when S has no pair differing by a, i.e.S intersect(S+a)is empty.
* Equal raw values at u,t imply p[t]-p[u]=-a*(t-u). For lag82 this is+a;
  for lag84 it is-a. Both contradict that support property, for every C/base/a.

Thus any full-corpus explanation within this constant-step progressive model
must allow at least one pair of support codes differing by its clock step.
Those are code positions, not established letters. The observed absence of
adjacent raw repeats cannot be guaranteed by the support arrangement alone in
this family. It could still depend on the actual text, output-dependent carrier
selection or another mechanism. N134/N151/N153arbitrary-support models are not
excluded; their synthetic carrier rejection is outside this hard-guarantee prior.
This does not prove the author used such rejection or the progressive model.

Budget: all695/1605prefix/full comparisons for ordinary first symbols,684/1578
for discarded/reset first symbols. Sixteen global raw bijections repeat the same
all-pair test and transport all three certificates exactly. Their77554combined
actual/control comparisons are invariant, not independent negative samples or
a significance test. No key/letter/language fit or source text was selected.

Before target testing,900small exhaustive support/step cases,35280code-pair/lag
cases and60108physical adjacent-pair checks passed. Sixteen fresh fullshape
supplied-key plants with independent supports26/37and random nonzero steps use
iidcodes WITHOUToutput rejection; all16576cells and72992relevant pair checks
pass. These verify mechanics, not blind recovery. Independent checker imports
no producer, uses lag enumeration instead of nested position pairs, bitset
support translation and physical wheel replay, and checks20418universal step/
q-minus-base residue cases for the three actual certificates. Three damaged
value/scope/coordinate artifacts are rejected. All runs completed exit0.

Exact input/key/code hashes in report/audit; soleactualdata/corpus.json/full1036
unchanged SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
No cardinality cap, specific initial key, seed or plaintext is required by the
exclusion. No historical mechanism/key/language/meaning/solution is established.
