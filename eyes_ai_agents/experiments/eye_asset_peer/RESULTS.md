# N157: exact eye-particle asset peer check

**UNKNOWN. No developer-build peer was identified.** The prescribed gate closed;
developer caller acquisition was not run. This is not an absence result.

The exact NUL-terminated `data/particles/eye.xml` occurs once in each installed
executable, with one raw little-endian address match each:

| Image | Asset file offset | Asset VA | Pointer file offset |
|---|---:|---:|---:|
| noita.exe | 12802064 | 16999440 | 7346145 |
| noita_dev.exe | 14407832 | 18605720 | 8481900 |

Neither reference has the required nearest `55 8b ec` prologue within the frozen
2048-byte backward window in its executable section. No alternate prologue was
tried. The known release post-unpacking helper at VA `0x61ec60` has 64 reachable
decoded instruction records in the acquired span and no decoded operand equal
to the exact asset address. Its semantic role remains unproved. Its original
call at file offset `0x21f22e` independently resolves to this entry. No callee
recursion or retuned fingerprint was attempted. No additional operand-referenced
ASCII strings qualified. The total cache is 5120 bytes.

The independent checker imports neither Capstone nor the producer. It rederives
PE arithmetic, complete literal/pointer inventories, bounded prologue searches,
cache bytes, operand fields, control-flow edge classes and reachable closure.
It checks 64 instruction records and 28 operand fields, independently reconstructs
the synthetic PE fixture and checks prefixed-return/branch-over-return fixtures.
Three altered actual-report address/cache/gate artifacts are rejected. This is
not independent decoding of normal instructions or semantic/runtime equivalence.

All exact source, producer, protocol, helper and cache hashes are in report.json;
checker and independent dependency hashes are in audit.json. Report SHA256:
`ed1c61f7b660933cd8054253b8c820b2b68a0feb8c684e52022d8f0ec87d68e5`.
Both installed executable hashes match the frozen protocol; provenance remains
local installed files, not authenticated original builds. Machine coordinates
are explicitly file offsets or VAs; byte spans are half-open. Full 1036-symbol
data/corpus.json is unchanged, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
No cipher fit, key recovery, plaintext prediction, language determination or
untouched evaluation occurred. The puzzle remains unsolved.

N121's failed fixed fingerprint and N122/N147's save-string lookups retain their
original scopes. The eye-themed save keys are the same source chain already
classified as AES-128 CTR inputs in N150, not independent Eyes evidence. The
user-provided save-format description agrees with that classification; its
original external source is not authenticated here. Its session_numbers key/IV
were not tested. No trial of save keys as Eyes keys follows from this evidence.
