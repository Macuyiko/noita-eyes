# Kotus v1 scan: no hits, and the known word is absent

The retained Kotus v1 list contains94110records and93696distinct NFCheadwords.
The exact spelling `lumikki` is absent. All nine first-word high32field lookups
are empty under the frozen CRC/serialization convention. No new word, key or
plaintext was recovered.

This is a concrete limitation of that dictionary test: it cannot recover even
the preexisting lumikki example because that candidate is outside the list.
It is consistent with the old no-hit report, but does not identify its cause:
the original2022list/version/parsing/comparison code remain unknown. We do not
claim an original byte-order mistake, replicate that historical scan or exclude
other word hashes. Lumikki was not inserted into the list to manufacture a hit.

## Frozen test

Only bare XML<s>headwords, NFC UTF8, exact case. No stripping, suffixes, NULs,
inflections, case variants, other encodings, CRCfamilies or field locations.
CRC-32/BZIP2 uses poly04C11DB7/initFFFFFFFF/xoroutFFFFFFFF/no reflection.
The preexisting selected relation fixes conventional big-endian digest bytes
equal to native highfield little-endian bytes. For lumikki the CRCinteger is
7486F6AC and comparisonfieldACF68674; they are NOT equal integers.

Nine targets only: high32bits of each panel's first packed64bit storage word.
They were derived from the sole canonical corpus and compared with cached
native extraction and N290's independently audited targets. They are part of
glyph storage, not a separately found checksum field. No remaining300halves,
binary strings, field boundaries or favorable substrings were searched.

All1036canonical cells were loaded unchanged. The question uses selected first
storage-word consequences, not a replacement/truncated corpus. Raw coordinates
are zero-based/header-inclusive/half-open; storageword0/high32is a distinct
coordinate convention. All target values previously exposed, including E1's
selected match, so this is retrospective rather than a blind prediction.

## Acquisition and checks

The original official archive URL returned403. The single predeclared fallback,
[Grammatical Framework's Kotus v1 XML copy](https://www.grammaticalframework.org/lib/src/finnish/kotus/src/kotus-sanalista_v1.xml),
returned200and3568717bytes, SHA256
3738b05b64b52983550019d6b6470cc60430a337ef0902d4ad2c72013eef953f.
Attribution: Kotimaisten kielten tutkimuskeskuksen Nykysuomen sanalista v1;
the retained file preserves its source text. The matching filename does not
authenticate identity with Stat_Quo's original copy. No other list/version was
added after the outcome. The current official2024list was not scanned.

Every distinct headword was hashed once by the direct table implementation.
All dictionary preimages were retained on lookup; one internal CRCcollision
field exists in the dictionary, unrelated to any target. Canonical checkword
123456789and selected lumikki mechanics pass. Bit-damaged query checks exclude
the original word, not necessarily every other dictionary word. These are
functional controls, not a statistical null/p-value or intent test.

Independent check.py uses a separate XML-field scanner and computes every hash
through reflected zlibCRC plus input/output bit reflections, comparing all93696
values with the stored vector. Closed-form radix powers independently reproduce
all nine target words from canonical trigrams, with native bindings. Exact word
order, empty matches, membership, collision count, damage controls and all source/
code/input hashes pass. No foreign code was executed and no failed outcome was
retuned. Original reverse-database search budget remains unknown.

Result SHA-256:
70927bac8f4a40ce5776d961a4ada8e4e816857dbea426c1a2e2f71b20ee98fe

Checker SHA-256:
392bf39ffb3b0452d1e3766928288ab0be714490adef9498b306f1a633fda28e

Recheck:

    uv run --no-project python -X utf8 -B experiments/kotus_crc/check.py

No automatic dictionary/encoding/field expansion follows this result. This
clarifies the reach of the old lead; it does not establish an intended hash,
Finnish plaintext or historical cipher key. The Eyes remain unsolved.
