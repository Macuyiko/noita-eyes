# N122: bounded references to two eye-themed literals

The observed uses of `ThreeEyesAreWatchingYou` and `SecretsOfTheAllSeeing`
occur alongside stats/streaks labels and XML paths. This supplies context for
the strings, not an Eyes key or a recovered cipher mechanism.

The frozen protocol and pre-disassembly context clarification are in
`PROTOCOL.md` and `CONTEXT_RULE.md`. Both installed binaries retain their N115
hashes. Each phrase has four exact pointer references in each image: 16 total.
Every reference pushes the phrase as a length-specified string. The supplied
Lua API documentation (two files) contains neither exact phrase. The bounded
registration rule found zero callback associations; its callee-tracing gate
therefore remained closed.

Eight distinct prologue contexts were retained within the original reference
windows. In each binary the adjacent string operands are respectively
`??STA/_streaks.xml`, `GameStreaks`, `??STA/_stats.xml`, and `GameStats`.
Only 8,192 reference-window bytes were cached. No game code was executed,
no callees followed, and no save files opened or decrypted.

The independent checker verifies PE mappings, all 16 raw references and their
cached windows, 682 instruction records, eight adjacent-string contexts, and
three deliberately damaged artifacts. `audit.json` reports
`PASS_BOUNDED_NAME_CONTEXTS`. Exact input, producer, and checker hashes are
recorded in the JSON artifacts. The full analysis corpus remains unchanged:
1,036 symbols, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
File offsets and virtual addresses are explicitly distinguished in the records;
intervals are zero-based and half-open. No plaintext fitting or evaluation was
performed. Previously inspected target data supplies no untouched holdout.

These bounded observations do not establish encryption-key/IV semantics,
runtime behavior, absence of indirect uses, historical authoring code, or
authenticated original-build provenance. Blindly treating either string as an
Eyes key is unsupported. The puzzle remains unsolved.
