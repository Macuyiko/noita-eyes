# Counterexample-guided exact card-pair embedding

Keep N612/N613 full model and failed gates; do not turn N614's relaxed
graphs into embeddings. Search relation graphs with degree and map
constraints, and accept only if exact graph reconstruction plus inducing
vertex-permutation replay succeeds. Thus acceptance is precisely the
specified pair-readout embedding, not merely a strongly regular graph.

Every true K_n pair graph has n-2 common neighbors for adjacent vertices
and four for nonadjacent vertices. For any candidate failing those laws,
add exact common-neighbor constraints for up to128 previously unconstrained
pairs, ordered by descending absolute discrepancy then eye labels. The
formula, including auxiliary eyes, is common=4*both_included+(n-6)*adjacent.
Boolean products are exact. These are globally necessary constraints,
not target-specific exceptions or a model change.

If a candidate satisfies the counts but fails exact reconstruction or
inducing-permutation recovery, forbid that entire relation/inclusion
assignment. For n>=5 the recovered card stars fix the root representation
up to vertex renaming, so such a failed graph cannot hide another valid
root representation. For n4 tiny controls, enumerate all pair labelings
instead of using the star recognizer. Record every candidate and cut.

Budget120 total wall seconds per model, max32 candidates, one CP-SAT
worker. Native solve gets only remaining wall budget. No unchanged restart
after UNKNOWN. Check all12 previous tiny models against their exhaustive
full embedding oracle; three fresh plants615000..615002 must each return
a full embedding, stopping at first failure. Only all three pass admits
the main/full target fits under the identical120s budget. Every accepted
embedding independently replayed. UNKNOWN is no exclusion.

All1036 sole-corpus symbols loaded, corrected raw coordinates, all already
exposed. No plaintext/key/language prediction or statistical significance.
This is a complete visible-action necessity test, still not a cipher-history
construction. No agents or old workspace code. Audit all generated cuts on
known physical fixtures and all returned graph/model semantics.
