# Fixed factoradic newline-preimage readout does not yield shared symbolic Morse

**Zero of48global configurations parses all nine messages.** The tested
readout is g(v)^-1(5)-2, where g(v) is the lexicographic S6permutation at
observed rankv0..82. This is the same hypothetical newline point5 used in
the exposed header work, not a searched action/point. Its four possible
values are assigned bijectively to dot,dash,lettergap,wordgap. No padding,
interior deletion, code extension or language fit is used.

Both h0ordinaryfirst (1036modeledcells) and h1ignoredfirst/bodyreset
(1027modeledcells) are tested under all24role assignments:432panel checks.
Either gap flushes a pending Morse code, empty gaps are permitted, wordgaps
coalesce to a space, and panel endflushes. The unchanged official N241ITU
table includes letters,digits,punctuation,accentedEand operating signals
(57entries/55distinctcodes). There is no26-character plaintext assumption.
An unlisted code is an exact failure of this declared grammar.

60individual panel/configuration checks parse, but no shared assignment
parses all9panels. Those partial parses are not plaintext leads; no readable
fragments were selected or used to change the grammar. The test excludes
ONLY this fixed readout+symbolic-Morse framing, not general factoradic,
Morse, stateful homophonic, timing or language hypotheses.

## Preflight correction before any target evaluation

The initial proposal incorrectly assumed g(v)^-1(5) could occupy five positions
1..5 and assigned five timed ON/OFFroles. The first assertion failed before
loading the target corpus: for ranks0..82, symbol0is fixed and symbol5cannot
occupy position1, leaving preimages2..5only. Thus the proposed five-class
recovery setup was invalid, not a target failure or Morse exclusion.
run_initial.py and PLAN.initial.md preserve this setup. The four-symbol
grammar above was explicitly amended and frozen BEFORE its target run;
the original timing result was not rewritten into a success. All target
data were globally exposed beforehand nonetheless, so no blind discovery
or independent evaluation claim is made.

Before actual evaluation, all24supplied assignments encode THE EYES 83 using
actual0..82homophones under this readout and recover the complete fixture.
A nine-dot negative fails (the longest listed error signal is eight dots).
These are grammar/mechanical checks, not blind cipher key recovery. A separate
checker uses a literal720-permutation lexicographic list instead of unranking
and regex dot/dash tokenization instead of the streaming accumulator. It
rechecks all432panel statuses, exact first-invalid raw spans/codes, full valid
texts,24known-role fixtures, all source/input/key/code hashes. No old solver
framework or external code is imported.

This is distinct from N241's five ORIGINALeye-glyph roles and padding, which
did not test a factoradic readout of whole trigrams. The new hypothesis was
motivated by the previously exposed header representation, not an authenticated
creator clue. No alternate point, forward action, composition, role or framing
was added after the amended target outcome. No null or p-value is claimed.

Solefull1036corpus retained. All positions raw0basedheaderinclusivehalfopen;
source glyphs are not substituted as a second analysis corpus. Body and
header convention remain unestablished. No actual plaintext/key is recovered.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
e8ef5d9bae7087ceff02a004c0c7b77b673fc42f62f09f8c7a0bcc3a71799f59.
Current plan/code/catalog/timing-source and fixture input/key hashes are in
result.json; checker and preserved initial-setup hashes are in check_receipt.json.
