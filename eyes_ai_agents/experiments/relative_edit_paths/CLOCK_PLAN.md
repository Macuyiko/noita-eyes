# Test one fixed clock on all minimum edit paths

Keep N357's independent read head per code, but use a single
position permutation P at every input. Allow arbitrary
initial decks. In an equal-code alignment at consumed
offset d=j-i, the relative map is F_d=g^d F_0 for one
permutation g conjugate to P. Substitutions still consume
both cells, and insertions or deletions change d by one.

Enumerate every minimum output-only edit alignment for
E1/W1 and E4/W4 at both raw starts, using exact suffix
potentials. Test necessary graph conditions for any g and
for g an 83-cycle. Edges compare paired outputs for the
same left label across offsets. Each connected component
must be embeddable in a cycle; base images for distinct
left labels in that component must remain distinct.
Stop at 200,000 paths per comparison and report any cap.
No plaintext is supplied. Scope is the minimum edit budget
only. Test the true paths of two arbitrary physical plants,
including a full cycle and a mixed inventory, as well as
small explicitly enumerated g/F0 pairs. All target data
were exposed. Survivors are necessary compatibility only.
