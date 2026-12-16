# Use ciphertext returns to screen potential plaintext passages

Test the N974 three-slot tree with independent arbitrary panel starts. A
consecutive return of the same ciphertext card requires that one of the
two endpoint input codes occur strictly between its emissions, by N995.
This remains a necessary condition on text characters when several codes
can mean the same character, as long as each code has one fixed meaning
and one code is consumed per character occurrence. Use the theorem on every return in
every panel. Test raw 0 included, raw 0 outside the body, and raw 0–2
outside the body. Do not assume the panels share a source offset.

Scan every full-length contiguous excerpt of five locally pinned sources
under three frozen normalizations. Use English Grimm, Finnish Grimm,
Sherlock Holmes, King James Bible and Crawford's Kalevala. Strip the
Gutenberg wrapper; test letters only, word spacing, and printable visible
text with case, punctuation and digits retained. No plaintext alphabet
size or language preference is imposed.

When one character has one code, also test N996's exact six-cell pattern
catalogue and the component capacity bound for proposed input characters
and ciphertext labels. Separately test the conditional E2 H1 period: its
30 aligned letters must match with shift 35, even with homophones, if the
input equality hypothesis holds. Count exact matches and maximal matches
at all complete source offsets before applying physical constraints.

Use N1003's independent raw-0 decks as a positive synthetic code-text
control, verified by forward replay. Embed each code word in a background
pool at a deterministic random offset and recover its position blind to
the offset, then repeat after merging pairs of code meanings for a
many-code positive. Check against brute force on small random sources
and independently audit every exact source survivor. Existing ciphertext
fits and all target cells are exposed; any surviving offsets are leads
for exact physical replay, not identified plaintext. Complete the entire
finite source inventory. Target data come only from data/corpus.json.
