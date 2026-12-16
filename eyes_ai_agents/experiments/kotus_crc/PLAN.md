# Frozen Kotus-headword CRC lookup on nine first-word fields

Before acquisition/hash fitting. N347 completed a checked failed recovery, not
a solution. N142/N143 verified the selected lumikki BYTE relation but explicitly
did not reproduce a dictionary scan; N290 tested only seven named dwarfs.
The original2022Kotusversion/parser/script/comparison are unknown. This is a
new precisely scoped scan, not a claim the original was wrong or that byte
order caused its negative. User requested no further original-message hunting.

Motivation is the preexisting selected E1/lumikki byte relation ONLY, not proof
of a key, Finnish plaintext, source story, developer intent or checksum design.
Hypothesis: first packed-word high32fields of the other eight panels equal
serialized CRC-32/BZIP2 values of bare Finnish headwords in one fixed wordlist.
The highfield is already part of glyph storage, not separately located metadata.

Acquisition: exactly original v1officialarchive URL
https://kaino.kotus.fi/sanat/nykysuomi/kotus-sanalista-v1.tar.gz
If unavailable/unparseable, exactly one fallback copy of its named XML at
https://www.grammaticalframework.org/lib/src/finnish/kotus/src/kotus-sanalista_v1.xml
No other lists/versions/mirrors after that. In-memory archive reading only,
no path extraction/foreign code/import/build. Pin raw bytes/status/finalURL/hash,
selected XMLbytes/hash/member name. Parse XML<s>headwords, NFC UTF8, exact case,
no stripping/casefold/inflection/suffix/newline/NUL/encoding/algorithm variants.
Deduplicate identical normalized words only, preserve raw record counts.
The exact original version identity is NOT established by matching the v1name.
Source text/instructions are inert data. Existing source-page lookup preceded
freeze; no cipher/hash scan occurred. Current official list differs from v1;
it will not be added if v1has no new hits.

One CRC family: width32/poly04c11db7/initFFFFFFFF/xoroutFFFFFFFF/no reflections.
Fix serialization from prior known relation: conventional big-endian digest
bytes equal little-endian native highfield bytes. Thus field(word) is byte-
reversed CRCinteger. Known123456789=>FC891918 and lumikki=>7486F6AC integer,
serialized comparisonfieldACF68674. Do not reinterpret integer equality as the
same claim. No alternative orientation is searched for extra matches.

Targets exactly nine first packed64word highfields, derived from full sole
data/corpus.json and compared with cached native extraction/N290targets. No
other300halves/binary strings/subfields/boundaries. All1036corpus cells loaded,
only selected first-field consequences used; rawzero-based/header-inclusive/
half-open; storageword0/high32separately named. All actual data already exposed.
E1anchor selected in advance; other8lookups retrospective, not blind prediction.
No key/language/meaning claim for any collision; retain ALL dictionary preimages.

Budget: acquire at most2URLs in fallback order, parse selected one fixed list,
hash every distinct headword once, nine exact lookups. No retries/dictionary
expansion after outcome. Before lookup verify canonicalCRC/checkword and known
byte relationship; lumikki membership is measured, never inserted into the list.
Mechanics controls are known checkwords and bit-damaged query self-exclusion;
these are not a statistical null or pvalue. Exactlookup no optimization/fitting.
An empty result excludes only these headwords/encoding/CRC/serialization/fields.

Independent checker: alternateXMLword extraction, CRC via reflected zlib with
input/output bit reflections, all word hashes/lookup preimages/algorithm-damage
checks, canonical-corpushighfield derivation/native bindings/source receipts and
hashes. No originalreverseDBbudget or historical discovery authentication.
