# Source hash serialization correction, after four completed cases

The initial producer used ensure_ascii=False for normalized-pool hashes, while
N264's pinned pool hashes use JSON's default ensure_ascii=True. Letters/space
are ASCII and matched; printable includes non-ASCII codepoints, so the initial
run stopped at its hash check BEFORE any printable search. Recomputing the
same dictionary with default JSON escaping exactly matches the old pinned hash
151dd64a51800b6af3ac6991d9da8eaf3ff0b138ee85ebfb3e2c2f8a1e8d3e5b.
No source character, normalization, query, budget, seed, predicate, threshold or
model is changed. Only serialization for hashes is corrected. Initial code and
partial result are preserved as run.initial.py/result.initial.json. The same
deterministic pass is rerun; the four already completed cases must reproduce
their full logical results (excluding elapsed seconds), and the remaining two
printable cases receive exactly their originally frozen budgets. This is not
a model extension, source replacement or rewriting a failed cipher test.
