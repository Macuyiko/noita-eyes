# N356: input-dependent affine slopes collapse under visible-state reversibility

**A nontrivial reversible plaintext alphabet requires one shared affine slope**
in the specific fully visible, stationary, universally available-code model
below. Giving each character its own multiplier does not add expressive power
there. This is a model-reduction theorem, not a decryption or a new exclusion
of the Eyes. It avoids an otherwise redundant large parameter search.

The model is

    O(next_ciphertext) = a_j * I(previous_ciphertext) + b_j  (mod83)

with fixed input/output bijections I and O; current ciphertext is the complete
persistent state. Every active input code j has a fixed plaintext meaning and
is available at every reached state. Multiple codes may mean the same character.
No plaintext alphabet-size cap or equality-of-passages assumption is used.
Zero slopes are included to cover memoryless substitution; if state updates
themselves must be permutations, retain only nonzero slopes.

For two codes with different slopes, their outputs agree at exactly one state:

    x = -(b_j - b_k) / (a_j - a_k)  (mod83).

Both input/output bijections preserve the collision. If the codes had different
meanings, the same preceding state and ciphertext continuation could represent
two different plaintexts. Because the visible state is the full state and future
code availability is unchanged, future symbols cannot repair that ambiguity.
Thus every cross-slope pair of codes must have the same meaning.

The collision graph is complete between different slope classes. Once two
classes are active, that graph connects every active code, including codes in
the same class through a code of the other class. All meanings therefore
collapse to one. A genuine multi-character alphabet must have a single slope.
Duplicate identical affine functions must likewise have the same meaning;
merge such duplicates before talking about the distinct-operation graph.

With shared slope a, meanings can be represented by a function of
O(next)-a*I(previous). This has different scopes:

- I=O=identity gives the existing N123numeric coefficient family.
- I=O=q gives a uniform-slope unknown-order family, not N123numeric coverage.
- Independent I/O remain a distinct mixed-alphabet family; this theorem does
  not equate those two bijections or supply either key.

N123's unsuccessful language fits remain heuristic, not formal family
exclusions. N276still depends on its explicit equal-input passage hypotheses.
N340's unknown-key timeouts remain UNKNOWN. None of their scopes is enlarged
into a claim that affine feedback, any language, or the Eyes are solved/excluded.

The corpus supplies a useful but limited fact: ALL83predecessor values occur
already in670internal prefix pairs with current raw positions
[2:floor(2*n/3)). One exact pair witness for every value is retained. This
avoids relying on an unvisited collision state IF universal availability and
full visibility hold. Coverage does not establish those assumptions or show
which hypothetical codes actually exist. No conflicting actual character
assignment has been inferred from the ciphertext.

Two explicit boundary examples are retained:

- State-dependent availability: over F5, A(x)=x and B(x)=2x have different
  meanings, but disabling B only at x=0 removes the collision. This is a
  restricted transition set, not an encoder for arbitrary messages.
- Hidden state: use states(x,h) in F5x{0,1}. A(x,h)=(x,h), B(x,h)=(2x,1-h),
  and a subsequent fixed flush(x,h)=(x+h+1,h) are all full-state permutations.
  From(0,0), A and B both display0 but leave distinct hidden states; the same
  flush then displays1or2. Future observations can distinguish them. The main
  theorem's fully visible-state assumption is essential. This is a tiny
  counterexample, not an Eyes key or a complete plaintext-decoding proposal.

Finite verification completed before asserting the result:

- All19764inactive/A/Bassignments over every affine operation in F2andF3;
  direct output ambiguity agrees with the theorem (35and1059valid cases).
- All6806normalized nonparallel intersections over F83; the checker forward
  enumerates every possible state, independently of modular inversion.
- Eight fresh supplied-key83state/83code fixtures, shared or independent I/O,
  slopes including0, fixed37meaning aliases:55112exact transitions checked.
  These are known-key mechanics, not unknown-key or language recovery.
- One global raw relabeling transports all83coverage witnesses exactly. This
  is invariance, not a statistical negative control or independent replication.

The independent checker builds collision graphs from equal-output buckets,
checks every assignment flag, root, known-key transition, explicit boundary,
source witness and hash. PASS. No optimizer, target key fit, plaintext lookup,
adaptive search, timeout or UNKNOWN result occurs here.

The sole analysis corpus remains all1036cells. Only the named670prefix pairs
are used for state coverage; the remaining data are not discarded or relabeled
as fixtures. All coordinates are zero-based, header-inclusive, half-open; the
stored source interval is [current_raw-1:current_raw+1). All corpus data were
previously exposed. This descriptive theorem/coverage check makes no held-out
prediction, language, key, historical-mechanism or meaning claim.

Result SHA256:
d8399d463ab8c7dd4e9452f9bbbf61a3c49c4aa55fd50c8b0c9cb465d1b29f66.
Checker SHA256:
222b0268841a94e3a17dd57619c58e6913fe8f3e233eb101164603fded1b5083.
Exact corpus, code, plan, small-case flags and supplied keys are hash-bound in
result.json and check.json.

Commands:

    uv run --no-project python -X utf8 -B experiments/affine_reversibility/run.py
    uv run --no-project python -X utf8 -B experiments/affine_reversibility/check.py
    uv run --no-project python -X utf8 -B verify.py
