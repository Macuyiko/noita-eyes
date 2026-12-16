# Fixed overlapping plaintext pairs cannot give a varying reading

Hypothesis: one trigram represents a fixed ordered pair of plaintext units;
consecutive trigrams overlap by one unit. There is no established evidence that
the Eyes use this encoding. It differs from N218's nonoverlapping two-character
source chunks and N238's greedy singleton/bigram tokens.

For each of 83 labels v, introduce endpoints L_v,R_v. Every observed adjacent
pair a,b imposes R_a=L_b. These are equalities, not plaintext guesses. The
adjacency graph is connected on ALL 166 endpoints already on the 688-cell
training prefixes. Omitting the first raw symbol of every panel leaves it
connected as well (679 training cells). Full-panel extension gives the same
result under both first-cell policies; no cross-panel adjacency is used.

Consequently L_v=R_w=x for every pair of labels v,w. Every decoded pair must be
(x,x), so this static interpretation permits only a constant plaintext string.
This conclusion allows arbitrary alphabet size, arbitrary symbol ordering and
homophones. An injective pair table is impossible. A non-injective table mapping
all labels to (x,x) remains compatible but supplies no varying plaintext.
No language, key, actual unit size or alternative cipher is identified.

Each of the four graph results includes a 165-edge source-grounded spanning
tree. The independent union-find checker reconstructs all constraints, validates
every tree coordinate and proves connectivity using only those certificate
edges. Producer graph traversal and checker union-find both match direct overlap
equations on 5,444 exhaustive tiny assignments. A known three-letter homophonic
pair plant retains its true assignment; the producer additionally checks a
known injective two-letter plant and a forced-collapse negative fixture.
Sixteen global label renamings run the same four builds and preserve the result.
These are representation invariances, not statistical nulls or independent
replications. The exact equality test has no key fitting or heuristic timeout.

All 1036 symbols were loaded from data/corpus.json; all target data had prior
exposure. Coordinates are zero-based, header-inclusive and half-open; a tree
edge at i uses raw positions i,i+1. The 348 reserved cells do not choose the
model, and do not provide an untouched historical forecast. Pair-plant arrays
and explicit input/key hashes were added to the receipt after the first run;
rerunning unchanged constraints reproduced all results. No model, parameter,
control, threshold or selection rule changed after evaluation.

Scope: fixed context-independent overlapping-pair encodings, as specified in
PLAN.md. Nonoverlapping tokens, variable/context-dependent codebooks, hidden
state, rearrangement and other interpretations remain open. No automatic
variant sweep follows this negative result.

Reproduce:
`uv.exe run --no-project python -X utf8 -B experiments/overlapping_pair_units/run.py`
then the same command with `check.py`. Input/plan/producer and synthetic input/key
hashes are in result.json; exact result and checker hashes are in check.json.
