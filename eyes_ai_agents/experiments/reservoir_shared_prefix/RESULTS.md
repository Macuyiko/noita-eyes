# A shared-prefix contradiction for the reservoir

Both encodings return UNSAT for full139, P4, and P4_data.
There is no head word satisfying the required release
chronology and the shared-prefix deck constraints under
these equality policies. The conclusion applies to the
shared-reset architecture where every read uses a fixed
head for its symbol and then swaps that slot with one of
the permanently unread slots. The destination may depend
on the entire ciphertext prefix. No specific lookup,
phase rule, or alphabet size is required.

The lazy solver adds a clause when two panels have the
same ciphertext prefix but their next uses of the emitting
head would require different loaded cards. It removes that
combination of head choices and absent intervening uses.
The independent encoding works directly at the five
branching ciphertext prefixes. In a common state, every
head has one card. Its first use in any descendant panel
must emit that card, since updates on other heads cannot
touch it. Therefore different demanded values at the same
head across branches are impossible. The bit-vector encoding
checks this condition with nested next-use expressions,
without the lazy clauses.

The candidate read heads are the complement of the 69
forced hidden labels from N483, a consequence of each full
assumed equality policy. No exact head count is set.
The result rules out a deterministic extension of the
per-occurrence schedule idea of N484 in this architecture.
It leaves different reset models, different update shapes,
and alternative equality policies outside its scope.

Small branch controls passed both encodings. The audit
reconstructed the five raw branching prefixes and checked
hashes and matching decisions. All 1036 cells were exposed,
raw 0 external, no prediction split. No plaintext or
historical key. Inputs and programs are hashed in result.json
and branch.json.
