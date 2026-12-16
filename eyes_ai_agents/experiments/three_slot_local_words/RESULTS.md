# Six-cell plaintext patterns around short returns

Under the N974 three-slot tree, W2 raw [19:25) reads 61,47,12,21,12,49.
Among the 203 six-input equality patterns, 74 have exactly one adjacent
equal pair in the required three-cell segment (the N994 lag-two rule).
Only 60 of those can emit the entire ciphertext equality pattern.
For example, the candidate input A B A A B A has its double in the
right place yet fails. All 60 admitted patterns have a literal six-step
83-card witness with an independently relabelable entry deck.

The same calculation covers all six-cell windows containing a lag-two
return in the raw-3 body of each panel. There are five return sites
and four overlapping placements per site. Each placement has one
ciphertext repeat. The two edge placements admit 61 patterns each,
and the two interior placements admit 60 each. These counts concern
patterns up to plaintext-symbol renaming, with a freely chosen chart
per pattern. They do not estimate probabilities or count full-message keys.

For completeness, fix a candidate word and name its used actors in
order of first appearance. Each actor's third slot is a head or tail
of another used actor, or an external slot. Enumerate every acyclic
choice of actor parents and every partition of external slots by
shared identity. Idle actors never move cards during the word, so
this projection covers every full chart. Conversely, use the spare
for the first external class and a fresh idle head for each other
external class. Attach all idle actors to the spare. This embeds every
enumerated forest in 41 actors. Initial deck labels can be chosen by
bijection whenever the emitted equality pattern matches. The N995
endpoint rule skips provably impossible candidate words before search.

All 10,935 six-input traces on three-actor parent-before-child charts
checked against physical updates. Every admitted pattern for the four
target motifs was embedded and replayed with 83 cards. A ciphertext
adjacent duplicate is the negative control. Full 1,036 cells previously
exposed. Raw zero-based header-inclusive, half-open coordinates.
result.json records corpus and code hashes and all witness charts
in first-occurrence input order. No language or historical key assumed.
