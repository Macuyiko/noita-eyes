# Frozen reference-path deduction check

Model: emit deck[h], swap positions h and (h+D)%n, rotate RIGHT S.
One common arbitrary permutation root; first head unrestricted; later heads
in [0,K). Reference starts at root rotated S, omitting the first swap.
For panel i let H_i be its first emitted card and P_i its passive partner.
Claim: while neither H_i nor P_i occurs in the observed body prefix, the
reference emits that prefix legally with precisely the same input word.
For m distinct H_i and a common prefix avoiding all H_i, fewer than m
distinct prefix cards ensures some such panel exists (P_i are distinct).

Falsifier: a physical common-prefix trace violating either implication.
No plaintext equality, no-double condition, prime n, or language assumption.
Finite budget: 90 seconds, n5 K2 and n7 K3, ALL D,S, ALL 2/3-element
nonce-head subsets, depth through four body cells, identity and reverse roots.
Enumerate all legal shared CT paths, INCLUDING nonce-label encounters.
These two roots are relabelings, not independent evidence; prove arbitrary
root transport separately. Check physical arrays against independent
card-position updates. Keep negative counterexample to unconditional paths.

Recovery check: this is a theorem/representation check, not key recovery;
no native solver and no target key fit. Replay existing source899000 byte
identically, report its six-panel five-cell reference word. Analyze full
data/corpus.json1036 only; explicit short intervals are deduction applications,
not a substituted corpus. All target data already exposed, no heldout score.
If valid, register exact scope and hashes; solver encoding is separate work.
