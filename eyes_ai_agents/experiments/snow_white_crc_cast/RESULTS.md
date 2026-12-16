# The exposed lumikki byte relation does not extend to seven Finnish dwarf-name tags

**None of the seven fixed names matches any of the other eight first-word
high32fields.** The prediction that all seven identify distinct panels fails.
The known lumikki/E1byte relation remains reproducible. No other names,
spellings, encodings, CRC conventions, field positions or byte orders were
selected after the failure.

The name list was fixed from the Finnish public-library reference answer:
[Finnish Disney dwarf names, answered19Dec2000](https://www.kirjastot.fi/kysy/mitka-ovat-disneyn-lumikissa-seitseman?language_content_entity=en).
The exact inputs were viisas,ujo,nuhanenä,unelias,vilkas,lystikäs,jörö,
each lowercase NFC UTF8without terminator. This tests Disney character-name
tags; it does not require or establish the plaintext's language. Nor does it
exclude Grimm/Lumikki texts generally (the Disney-specific names are a
separate hypothesis).

CRC32/BZIP2 uses the same fixed polynomial/init/xor/no-reflection convention
as N142. The selected original relation is NOT numerical integer equality:
CRC(lumikki)=0x7486f6ac; the E1storedhigh integer is0xacf68674. The digest's
big-endian bytes equal the native immediate's little-endian bytes. That SAME
byte relation was used for every new name, with no endian grid or algorithm
selection. The original reverse-hash database/search budget remains unknown;
no probability or significance is assigned to the original hit.

Targets were regenerated from solefull1036data/corpus.json using the verified
26trigramrowpair geometry and greedy base7unsigned64format. All nine first
packed words match N115's native extraction. The highword field is part of
visible glyph storage, not a separately discovered checksum/label field.
Only its possible semantic origin was hypothesized here.

Budget: seven new hashes against eight previously untargeted first-word high
fields (56prediction comparisons). The implementation also cross-checked the
seven names against the already exposed E1field, seven extra diagnostic
comparisons beyond the plan's stated budget; all are negative too. That
overrun is disclosed and did not affect word selection or the failed main
prediction. lumikki is a replay/calibration, not a new hit.

Before actual evaluation the canonical123456789check and exposedlumikki
relation passed, and two shuffled eight-slot synthetic field tables recover
all seven supplied names, with a one-bit damaged field losing its match.
These are lookup/mechanical checks, not blind plaintext recovery. Independent
check.py uses GF2polynomial longdivision instead of a bytewise CRCregister,
direct coordinate formulas and base7power-sum word selection instead of
stream accumulation, and checks every named input/hash, source word, match,
positive field fixture and damaged-slot failure. No external code is imported.

All data exposed/no holdout, no control p-value or corpus replacement.
All1036cells loaded; the first26trigrams per panel generate the first row,
and only first-word storage-token prefixes enter the comparison. Rawpositions
zero-based header-inclusive half-open; storage word0/highhalf is a different
coordinate domain. No key, cipher mechanism or plaintext is identified.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
dfd40cea06afe5fc03bc2000afa6559321a5f4cb2cdb9f17a1764a23e6e3b8ac.
Exact UTF8inputs/input hashes/CRCs/byte-order comparisons/native-source/plan/
code/corpus hashes and all target fields are in result.json; the independent
checker/result hashes are in check_receipt.json.

This rejects only these seven Disney-name tags in these exact eightfields,
not the original lumikki relation or every fairytale/source interpretation.
It supplies no basis for a larger character/dictionary/encoding search.
