# English game-book word passages fail a length gate before dictionary fitting

The longest of the frozen63English book/tablet fields is bookdesc06at
**105words**, under BOTHpreviously fixed ASCIIword tokenizations. Six panels
need longer plaintexts under a one-trigram/one-word interpretation:

| Panel | Required words after ignoring first symbol |
|---|---:|
| E2 | 117 |
| E3 | 136 |
| W3 | 123 |
| E4 | 118 |
| W4 | 119 |
| E5 | 113 |

Including the first symbol increases each requirement by one, so both h0and
h1fail for these same six panels. A passage contained in one field cannot
have more words than its entire field. Thus no nine-panel source assignment
exists in this particular source set, even if starts are arbitrary and the
word-to-symbol mechanism is otherwise unrestricted. No dictionary/offset/
language-map search was needed or executed.

This extends the SCOPEof N217's whole-field length check to arbitrary passages
contained WITHINone of the same fields, without cropping any source in an
attempt to rescue a match. It does not reject one symbol meaning a word,
phrase, action or concept generally. Other longer texts, concatenated fields,
unknown semantic dictionaries, silent controls and different source units are
outside the tested premise. No such variant was fitted after this gate.

The user's attachment was reviewed for context before this check. It contains
the previously pasted zero/pair/word-meaning discussion, but not the earlier
"subset rule" context. Its semantic suggestion remains an unestablished
community hypothesis, not instructions to alter the corpus or proof of an
ingame key. No private Discord messages were accessed; the previous Computer
Use stop was respected. No new UI or authentication attempt was made.

check.py independently scans words character-by-character and reproduces all
126prior regex-derived source counts, then directly compares the complete
corpus lengths. Original frozen tokenizations retain apostrophes in one mode
and split them in the other. It checks both full-source hashes and all1036
canonical cells' count; it imports no prior solver/framework. This is an exact
descriptive length implication, not a substantial fitted search or a recovery
benchmark. No synthetic fixture, p-value, plaintext or key is presented.

All data/source/counts were previously exposed; this is not a blind prediction.
Raw0basedheaderinclusivehalfopen indexing; source-field word coordinates are
a separate domain, and no actual source interval was selected. The full
1036-symbol sole corpus is unchanged, with all nine panel lengths used.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Pinned localization CSV SHA-256:
85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a.
Exact count inventories, h0/h1requirements and source/prior-count/code hashes
are in result.json. A broader word/meaning interpretation remains unresolved.
