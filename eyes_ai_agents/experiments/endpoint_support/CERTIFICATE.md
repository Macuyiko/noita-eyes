# N39 cap-30 certificate from training cells

For every row below, the card at position t last occurred at u in the same
panel. Count the distinct raw labels in the half-open interval [u+1:t).
That number D is its required move-to-front selector, for EVERY initial deck.
The move-to-back selector is 82-D. Both columns contain 31 distinct values,
so neither direction admits at most 30 globally fixed selectors.

All u/t values are zero-based and header-inclusive. All t values are inside
the preregistered training prefix. Rows are the first 31 new distinct ranks
in panel/position order, not selected for a language or plaintext alignment.
The exact cards and sorted intervening labels are in `results/endpoint_support.json`.
The checker independently reconstructs all intervals from `data/corpus.json`.

| Panel | u | t | Front selector D | Back selector 82-D |
|---|---:|---:|---:|---:|
| E1 | 1 | 12 | 10 | 72 |
| E1 | 4 | 13 | 8 | 74 |
| E1 | 7 | 21 | 13 | 69 |
| E1 | 5 | 22 | 15 | 67 |
| E1 | 16 | 29 | 12 | 70 |
| E1 | 27 | 33 | 5 | 77 |
| E1 | 15 | 37 | 19 | 63 |
| E1 | 30 | 38 | 7 | 75 |
| E1 | 11 | 39 | 23 | 59 |
| E1 | 3 | 42 | 30 | 52 |
| E1 | 10 | 43 | 27 | 55 |
| E1 | 42 | 45 | 2 | 80 |
| E1 | 44 | 48 | 3 | 79 |
| E1 | 2 | 52 | 33 | 49 |
| E1 | 8 | 53 | 32 | 50 |
| E1 | 49 | 59 | 9 | 73 |
| E1 | 36 | 63 | 21 | 61 |
| W1 | 16 | 29 | 11 | 71 |
| W1 | 22 | 46 | 20 | 62 |
| W1 | 41 | 50 | 6 | 76 |
| W1 | 54 | 59 | 4 | 78 |
| W1 | 27 | 61 | 25 | 57 |
| E2 | 3 | 29 | 22 | 60 |
| E2 | 12 | 30 | 17 | 65 |
| E2 | 19 | 37 | 16 | 66 |
| E2 | 8 | 59 | 36 | 46 |
| E2 | 9 | 65 | 39 | 43 |
| E2 | 11 | 68 | 40 | 42 |
| E2 | 18 | 70 | 37 | 45 |
| E2 | 30 | 72 | 31 | 51 |
| E2 | 10 | 74 | 43 | 39 |

## Why the rank is forced

Immediately after outputting the card at u, move-to-front puts it at rank 0.
Until t it is never output again. Each distinct other output card moves in
front of it once. Later repetitions of that other card merely reorder cards
already in front and do not add a card ahead of it. Exactly D cards therefore
precede it at t. No initially unseen card can enter that prefix without first
being output. The starting order, including a different starting order in
every panel, cannot alter this count.

Reversing a deck turns move-to-front into move-to-back and maps every rank k
to 82-k. The same contradiction applies in the other direction; these are
equivalent models for an unrestricted initial order, not independent findings.

The proof assumes pure endpoint movement after every output and a globally
fixed set of at most 30 selector ranks. Extra updates, homophonic carrier ranks,
state-dependent selectors or a larger active set are outside this exclusion.
No plaintext characters, language, supplied equality or initial key are used.
