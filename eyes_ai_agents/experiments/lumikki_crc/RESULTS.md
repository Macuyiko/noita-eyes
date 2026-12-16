# N142: LUMIKKI CRC byte match, with an important numeric endianness distinction

Independent calculation confirms this BYTE relation:

* CRC-32/BZIP2 of the exact ASCII bytes `lumikki` is the integer0x7486f6ac.
  Its conventional big-endian digest bytes are74 86 f6 ac.
* E1stored word0 is0xacf686745634505c. Its high32integer is0xacf68674,
  whose little-endian machine immediate bytes are ALSO74 86 f6 ac.
* The two INTEGERS are NOT equal; they are byte reversals. Neither the BZIP2
  integer0x7486f6ac nor the reflected CRC32integer0x5bfc21b9 appears among
  the300stored32bit integers. The byte-order relation occurs once among those
 300logical halfwords: E1word0high, immediate file offset2220489, storeVA6417862.

This reproduces a byte-level relation behind the public claim, not literal
numeric equality. The original foreign audit script was inaccessible, so its
chosen serialization convention remains UNREAD; we do not claim its code has
the same numerical wording as the README. No dictionary, case variants,
additional CRC algorithms, binary-wide scan or favorable substring search was
performed here. The serialization audit is explicitly AFTER the numeric mismatch
and uses the already-computed CRC/existing300fields; it does not rewrite that
numeric failure as success or supply a new discovered word.

The literal input and hash family were selected by a public README BEFORE this
local calculation. We do not know the original reverse-word-search budget,
which wordlists/algorithms/byteorders were tried or how the location was selected.
Therefore no chance probability, intended easter egg, construction key,
Finnish-language hint or plaintext/source-text identification is established.
The match is concrete, but presently unclassified. The external dictionary
scan and engine CRC absence/reuse claims were NOT locally reproduced/adopted.

Source: https://github.com/mvelzel/eye-vibe, targeted READMECRCpassage. It
reports high0xacf68674/BZIP2/standardCRC32contrast and broader interpretations.
Only that narrow literal claim was checked. CRC parameters independently
confirmed by the CRCRevEng catalogue:
https://reveng.sourceforge.io/crc-catalogue/17plus.htm#crc.cat.crc-32-bzip2
Width32/poly04c11db7/initffffffff/no input-output reflection/xoroutffffffff;
canonical123456789check0xfc891918. Conventional reflected CRC32check iscbf43926.
Our MSB-first register implementation reproduces those vectors; independent
GF(2)polynomial long division reproduces both check and selected-word hashes.
The reflected contrast is independently reproduced by bit reflections around
the polynomial calculation, without importing the producer/binascii algorithm.

Storage verification: N115extraction/audit/disassembly/code bindings still agree.
All300logical fields are rechecked against the cached instruction bytes (297
unique MOVstores due sharedtails), including little-endian immediate decoding.
An independent original E1glyph-block parser greedily repacks the first22visible
storage tokens plus final base7padding0 into the exact same64bitword; adding
the23rdtoken would overflow. The word is therefore part of the glyph storage,
not a separately located string/checksum field. This does not establish how or
why the original cipher author chose those visible glyphs.

No fresh binary scan or executable run. The installed executable associated
with N115has SHA256808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd;
original-build/depot authenticity remains unresolved. Our cached-byte checks
do not establish occurrence counts across the entire executable, only the300
recorded halfwords. The current public source's stronger engine claims remain
unverified here. No foreign code was executed or imported.

Record correction: run.py originally used an UNCONDITIONAL success status even
though its actual numeric match lists were empty. Both original run.py and
report.json are preserved, including that misleading status. correct_record.py
adds report_corrected.json, binding the original bytes/hash and classifying the
result NUMERIC_CRC_CLAIM_MISMATCH_WITH_BYTE_ORDER_EQUALITY. The numerical inputs,
outputs and empty match lists are unchanged. Independent check.py explicitly
rejects that original status as a justified result label, verifies the corrected
classification, all raw fields/packing, and3damaged input/word/endianness claims.
Audit PASS_NUMERIC_MISMATCH_AND_UNIQUE_BYTE_ORDER_MATCH.

Provenance: two exploratory75%metric queries surfaced the READMEclaim before
the new protocol. Prior N73exact-projection audit/N78source lookup were reviewed;
the original75%metric remains unresolved, no new score/window was selected.
After freeze4URLopenattempts: original audit script503UNKNOWN, catalogueall
timeoutUNKNOWN, READMEandcatalogue17plus rendered;2cachedfinds locate exact
passages. No additional queries/acquisitions after the4open cap. Rendered
responses are cached, not rawHTTP or authenticated mutable-branch history.

Hashes for input bytes, producer/corrector/checker/protocol, original/corrected
records, source caches, N115evidence and raw glyphs are in report_corrected.json
and audit.json. Commands: uv run --no-project python -X utf8 -B
experiments/lumikki_crc/run.py, correct_record.py, check.py. Original artifacts
should remain unchanged; do not rerun the producer over its preserved report.

Sole actual corpus data/corpus.json1036cells unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Cipher positions zero-based/header-inclusive/half-open; storageword0is an E1
word index, high32a numeric half, and machine/file offsets are separately named.
All actual data exposed. No cipher/key/language/meaning/solution established.

Next useful evidence would be original discovery/serialization provenance or a
frozen predictive consequence of the literal word. Do not assume SnowWhite text
or Finnish language, use the word as an established key, inherit the remote
hash-search statistics or promote a byte-level coincidence to decryption.
