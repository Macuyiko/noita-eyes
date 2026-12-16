# Canonical base83 bytes plus the exact save CTR pairs do not yield UTF8text

**All36decodes contain invalidUTF8.** Two exact known/user-supplied key/IVpairs,
two first-cell framings and all nine panels were tested, without parameter
fitting. This excludes only the complete container/key/mode/UTF8hypothesis,
not AES, binary/compressed messages, unknown keys or other ciphers generally.
No plaintext or Eyes key was recovered.

The exact pairs were:

| Source status | Key (16bytes) | Initial counter (16bytes) |
|---|---|---|
| N150native stats-route verified | SecretsOfTheAllS | ThreeEyesAreWatc |
| User-provided session documentation; not native-verified here | KnowledgeIsTheHi | WhoWouldntGiveEv |

N150proved the stats save-route algorithm, not an Eyes connection. That boundary
is unchanged: these phrases are never adopted as historical Eyes keys. This
new calibrated test specifies one complete byte-container hypothesis rather
than expanding the native source callgraph or searching string/key variants.

Each panel is an MSB-first base83integer, converted to minimal big-endian bytes.
h0includes raw0; h1explicitly ignores raw0. AES128CTR uses an empty separate
nonce and the full16byte counter above in big-endian increment order, resetting
per panel. No leadingzero byte-width guesses, reversal, counter offset, hash,
padding, compression or symbol permutation was fitted. Every output byte is
retained in hexadecimal, with the exact first UTF8error byte interval.

This representation is only a hypothesis. The native base7storage format and
the83-symbol observation do not establish that the glyph payload is a base83
encoding of bytes. UTF8also is a declared plaintext-format hypothesis, not
an established language fact. All source/corpus data were exposed; there is
no unseen split, score selection, p-value or recovered text fragment.

Before actual evaluation, fixed fresh English/digit/Finnish-Unicode fixtures
for nine cases perpair roundtrip through AES, base83 and both header framings
(36fixtures). Fixtures have their own explicit lengths and never replace
the full target corpus. No resampling or ciphertext leading-zero correction
occurs. The minimal-byte container does not preserve arbitrary leadingzero
bytes; that untested width variation is explicitly outside the model.

The initial NISTvector transcription omitted one hex6in block2ciphertext;
its assertion failed BEFOREtarget evaluation. The original code is preserved
as run_before_vector_fix.py; correcting that vector did not change the cipher,
container, keys, fixtures or target. The corrected four-block test matches
[NIST SP800-38A AppendixF.5.1](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-38a.pdf).
PyCryptodome3.23.0performs the producer AESCTR operation; its installed API
documentation confirms the full counter's big-endian increment convention.

The independent checker imports no Crypto module or producer. It implements
AES128key expansion, substitution/shift/mix/roundkey and big-endian CTR in
plain Python, using the explicitly hash-pinned N150native Sbox as shared
table input. It passes the standard AESblock and four-block CTRvectors, then
agrees on all36actual decoded byte strings, every UTF8error interval and all
36fixture plaintexts. Radix conversion uses direct power sums/byte extraction
instead of Horner/divmod. Exact source/input/key-IV/code/plan hashes are saved.
This validates the finite operation, not machine equivalence to the game
save routine or original-build authenticity. No game or save was executed,
decrypted in place or modified.

Whole sole1036data/corpus.json was loaded. h0models1036digits, h1models1027;
raw0basedheaderinclusivehalfopen coordinates are distinct from byte offsets
after radix conversion. All key/source assumptions remain visible.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
16d1b45b9010bdbc5eb189fa16e2a0eb8fe568e34ef23603d5ef7e5872a5dc0a.
Input/key-IV/plan/code hashes are in result.json; checker/Sbox/preserved
initial-vector-code hashes are in check_receipt.json.

Stop the themed save-key route here. A meaningful reopening needs an independent
Eyes/container/key connection, not the phrase's imagery or more byte/key variants.
