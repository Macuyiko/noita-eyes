# Hidden contexts per visible symbol

Treat aligned plaintext inputs as hypotheses. A state is the full
state immediately after its eye is emitted. State equality implies
the same eye. A fixed input is an invertible state update. If two
aligned input occurrences lead to incompatible states, their source
states are incompatible; the converse follows by invertibility.

Propagate the forced inequalities to closure. For each visible eye,
bound the number of hidden contexts by the size of a certified
clique of incompatible occurrences. Also use an exact k-coloring
of each incompatibility graph as a ceiling on what this particular
graph can prove. A coloring alone is not a cipher-state assignment.

Use the four N577 windows with both entry conventions and add
N575 full or N576 repeat-only Caboose ties across each gap pair.
Never treat a deleted position as a missing ciphertext transition.
Use N577 alone and Caboose alone as sensitivity cases. All corpus
and all windows are previously exposed. Deduplicate identical
input partitions, with at most 20 closures. No solver or language
search. Check a planted reversible three-context construction and
independently reproduce each closure by a rule scan.

For two contexts, equal-eye state comparison is XOR of two bits.
Different eyes are automatically different states. Under a tied
input the before and after comparison must be equal. Solve these
linear equations exactly, first with a second context permitted
only for eyes already proved to need it, then with two allowed
for every eye. One pass per distinct policy and assumption.
Replay all input classes as partial permutations. The check
allows a separate input symbol per unconstrained class, so it
measures state compatibility without establishing a small alphabet
or unique plaintext decoding. The three-context plant must fail
in two contexts. A fresh two-context projection of it must pass.
