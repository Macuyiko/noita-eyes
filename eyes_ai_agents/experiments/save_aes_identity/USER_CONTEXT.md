# User-supplied save-format explanation

During N150, after the local table/helper comparison and independent audit had
completed, the user pasted documentation describing Noita save formats.
Relevant selected contents: encrypted `.salakieli` files use AES128 in CTR mode;
longer binary strings are truncated to16bytes; `stats/_stats.salakieli` uses key
`SecretsOfTheAllS` and IV `ThreeEyesAreWatc`; `_streaks.salakieli` also uses
AES128-CTR and contains streaks. The user also supplied an unrelated per-run
session_numbers key/IV and plaintext-format descriptions, not tested here.

This is a selected summary of user-provided text, not an authenticated website,
API export or independently retrieved primary source. No origin URL was supplied.
It agrees with the exact local prefixes and explains the save-data context. It
was not used to select tables, algorithms, inputs or prefixes before evaluation.
Do not count this as independent build/creator authentication or an Eyes link.
