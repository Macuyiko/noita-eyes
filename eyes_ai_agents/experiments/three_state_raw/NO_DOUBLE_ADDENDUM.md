# Separate structural question, declared after the general actual timeout

The general H3/K37 actual feasibility run is UNKNOWN and remains so. No model
change can turn that timeout into an exclusion. All original three jobs retain
their original model and budgets.

Separate model: H<=3 deterministic locally injective readout states, output
availability D_c for each symbol c. Universal no-adjacent-identical-output
for all valid input pairs implies f_c(s) not in D_c at every available state
s, where f_c is the decoder's next-state function for symbol c. With three
states, every such nonempty partial function has constant image: for |D|=1
there is only one argument, and for |D|=2 its complement has one element.
|D|=3 is impossible. Hence state after c is a fixed class g(c). Every observed
bigram c,d forces g(c)!=g(d), since d cannot be available at its own exit
class. The raw undirected bigram graph must therefore be three-colorable.

Test/falsifier: seek just a four-clique in that graph, independently of any
plaintext ties/reset/alphabet cap, with a direct pair-position certificate.
Budget: lexicographic first four-clique among83 labels; enumerate all allowed
partial functions for H1..4 to check the H3 lemma and exhibit its H4 boundary.
No optimization or statistical controls/pvalue. This is an exact implication,
not evidence that universal no-double is the correct interpretation of the
observed absence. All data exposed. Both producer and separate checker use
the complete corpus; no ciphertext relabeling or altered grouping.
