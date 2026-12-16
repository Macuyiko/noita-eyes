# Fixed words: no whole-game-book match in the selected snapshot

The fixed pass tested all 63 complete selected English book/tablet fields under
two word tokenizations and two first-symbol policies against all nine panels.
There are 2268 pair/mode checks; 2266 fail word-count equality. Both remaining
checks are the same E1/bookdesc07/h=1 alignment under the two tokenizers and
fail on the same repeated symbol. These are not independent replications.

Concrete contradiction, canonical zero-based header-inclusive positions:

- E1[1] = E1[12] = 66.
- The proposed source's word[0] is "among", word[11] is "there".
- With h=1 those words occupy full positions 1 and 12 respectively.
- Therefore no fixed trigram-to-word function can encode this proposed whole
  passage, even allowing multiple trigrams to mean the same word.

No prefix survives to frozen suffix prediction. No recovered mapping, plaintext,
language identification or evidence for or against semantic encodings generally.
The exact scope is these complete selected English fields in N16's pinned
snapshot, the two specified tokenizers, h=0/1, and a static word map. Other
texts, languages, phrases, syllables, dynamic rules or broader logography were
not tested or excluded. No target/source data was unseen.

The global affine relabeling control has identical outcomes as required; it
preserves all equality patterns and supplies no statistical significance.
Two tiny planted map/suffix cases and tokenization sanity checks pass before
the actual pass. An additional independent direct CSV/corpus check confirms
the 98-word eligible field and explicit 66/among/there contradiction. No new
variants or crop searches were added after evaluation.

`result.json` contains all 2268 outcomes, source word counts, and exact
corpus/source/code/plan SHA-256 hashes. No key survives; no cipher solution is
claimed. The full 1036-symbol sole analysis corpus is unchanged.
