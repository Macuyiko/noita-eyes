# One formulaic-prose source pass

Hypothesis: nine plaintexts are arbitrary contiguous excerpts from Project
Gutenberg English King James Bible #10. This is speculative, motivated by long
formulaic openings, not a Noita creator statement, Fi marker, or known crib.
No source or language is established. One source only.

Model: first symbol external; common-reset deterministic causal encoder with
one output per plaintext character and an injective readout at each reachable
state. Under this model equal initial plaintext and ciphertext prefix lengths
coincide. Exact nine-body prefix shape and lengths are those of N250:
root2/P24/Q5/Q4-9/Q3-20. These are model premises, not Eyes facts.

Freeze: download only https://www.gutenberg.org/ebooks/10.txt.utf-8 (redirects
allowed); isolate between Gutenberg START and END marker lines; lowercase;
replace every maximal non-a-z run with one space and trim. Verse numbers and
headings are not manually removed. Only this normalization. Source coordinates
normalized zero-based half-open. All 1036 corpus cells loaded unchanged from
data/corpus.json; raw coordinates zero-based header-inclusive half-open. All
target previously seen; retrospective necessary-condition source screen.

Budget: one complete N250 search on this text, one on retained PG1661 Sherlock
Holmes normalized identically, and the N250 synthetic exact-tree positive plus
root-damaged and uniform negatives. Same all-starts search, stopping at first
full witness for each; 180 wall seconds per source, timeout UNKNOWN not exclusion.
No translation/key optimization, extra editions, normalizers or more books.
Hash inputs and code before search. Match means prefix compatibility only.
Failure excludes only this exact source/model conjunction.

Recovery: repeat N250 known synthetic source fingerprint recovery before real
source; positional injective encoding must preserve its signature. Existing
N250 search helper is small current-workspace code, hash-bound, no old framework.
Independent checker uses prefix dictionaries and Hall subsets rather than
sorted suffix groups/backtracking, directly validating complete witnesses.
Controls do not give source probabilities. No near match becomes plaintext;
no further source sweep follows this result.
