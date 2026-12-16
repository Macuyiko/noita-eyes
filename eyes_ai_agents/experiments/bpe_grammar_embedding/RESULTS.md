# Exact grammar fit for the frozen 83-token BPE tokenizer

The frozen N382 tokenizer admits at least **29,502,138,035,994,624,000**
distinct full-corpus substitutions in each treatment of the first symbol.
Neither natural-prose control recovered its planted substitution from the
grammar. The best possible token-frequency match on the Eyes is worse
than any of 32 sampled Grimm passages at each corpus length.

## Compatibility and recovery

The tested model is a single bijection from the 83 eye values to the 83
tokens in the Holmes-trained grammar. Apply the 56 ordered merge passes
independently to each panel. N383 shows that canonical output for this
grammar is exactly characterized by its allowed adjacent token pairs.

The 299 forbidden ordered pairs distinguish 58 classes of tokens by
their incoming and outgoing constraints. There are 53 singleton classes,
two classes of size 2, two of size 4, and one of size 18. The SAT model
assigns each eye label exactly one class, with each class receiving
exactly as many labels as it has tokens. Every observed adjacency must
have an allowed class pair. Any bijection within each class then has
identical adjacency constraints. The product of the class factorials
is 14,751,069,017,997,312,000 keys per class assignment. The solver found
two different complete class assignments in each Eyes framing. Both
representative keys literally re-encode every panel, and all 83 labels
occur in both framings. The resulting counts are lower bounds.

For prediction, the first seven panels alone specify the SAT constraints.
The first two different class assignments were retained in solver order
and expanded to keys by ascending label and token ID. W4 and E5 were
then evaluated together. Separate full-corpus calls measure compatibility.
All calls used Glucose 4 with a 100,000-conflict budget per candidate.
Every case found two assignments before 60 total conflicts. The controls
use disjoint Grimm token passages at offsets 55,000 and 95,000, the exact
panel lengths in each framing, and independently shuffled codebooks.

| Case | Forbidden adjacencies on W4 and E5, by key | Correct reserved tokens, by key |
|---|---:|---:|
| Eyes, raw 0 retained | 6 / 5 | — |
| Eyes, raw 0 external | 7 / 6 | — |
| Prose control, retained lengths | 2 / 2 | 2 / 2 of 234 |
| Prose control, external lengths | 2 / 2 | 0 / 0 of 232 |

None of the frozen keys canonically re-encodes either reserved panel.
Canonical fits to all nine panels still exist. This contrast measures
what grammar-only fitting can recover with this candidate selection.

## Frequency check

Sort the observed counts and the frozen Holmes frequencies in descending
order and pair them. By the rearrangement inequality this minimizes
cross-entropy over every bijection, even without the grammar constraint.
The observed entropy does not depend on the mapping, so the same pairing
minimizes KL divergence. Enforcing the grammar can only raise the minimum.

| Eye cells | Exact minimum KL, nats/token | Range across 32 Grimm passages |
|---|---:|---:|
| 1,036 | 0.088574 | 0.008332–0.035579 |
| 1,027 | 0.084995 | 0.007584–0.034884 |

The comparison uses the first 32 nonoverlapping token blocks at each
length and the same best-relabeling calculation. The two length-specific
samples overlap each other. They are a descriptive calibration from one
source. They match length and tokenizer, with unconstrained repetition
and vocabulary coverage. This counts against direct substitution with
this tokenizer on prose resembling the calibration. Other tokenizers,
source distributions, and a subsequent cipher layer remain possible.

The independent audit uses byte replacement to rebuild all 6,889 pair
rules, checks the grammar classes and key count, literally replays the
16 retained witnesses, and recomputes all 64 reference scores.
The sole target is the previously examined full corpus in
`data/corpus.json`. Positions are zero-based, header-inclusive and
half-open. Prose offsets refer to tokens in a separate reference stream.
The corpus, grammar, prose, producer and key hashes are in `result.json`.
