# Blind ranking of opening words

Reuse the fixed R3 alphabet, rule interface, and lexicon from N1165. Generate
two fresh arbitrary decks and word fixtures with generator indices 2 and 3.
Use the same seven training panels and reserve W4 and E5. No source words,
root chart entries or separator positions enter ranking or recovery. The
generator and dictionary are shared with N1165, so this is a search capability
test under its English grammar and opening construction.

Enumerate every admissible E1 opening word including its space. For each,
count up to 32 compatible word choices at the second word of E1 and the first
word of each other distinct training ciphertext prefix. Group those other
prefixes by their first 16 cells with the earliest representative retained.
Omit groups whose first 16 cells also match E1. Reject a candidate only when
any probed frontier has zero choices. These are necessary per-panel checks.
Rank surviving candidates by the product of capped counts divided by the
product of the corresponding unconditioned counts (constant across seeds
and therefore implicit). Lower values indicate a greater reduction in local
options. Break ties by lexicon order. Compare the true word's rank against
unchanged lexicon order among exactly the same surviving seeds, and report the
optimistic and pessimistic rank if scores tie. Decide rank before accessing the
source words. Do not use the scores as probabilities.

Try the first eight ranked seeds on the full training split, each with a
4,000 expanded-node or 5-second cap. Deduct that seed's true chart status and
report all complete training keys only after the search has selected them.
Pass the gate only if both synthetic decks recover exactly and their frozen
decoders predict all 232 reserved heads each. If the gate passes, repeat the
same algorithm on the two rule settings frozen in PLAN.md. Otherwise keep
the target sealed. Capped results are recovery diagnostics.

Check opening enumeration and probe counts against a direct physical
origin-deck walk over the complete lexicon on sampled candidates. Audit the
recovered keys independently. Record all ranks and seeds as well as hashes.
