# No literal marker-to-locale consumer recovered in the bounded installed lookup

The local localization folder has11language XML definitions and matching
CSV columns: en,ru,pt-br,es-es,de,fr-fr,it,pl,zh-cn,jp,ko. There is no Finnish
locale file or fi column in these inspected current assets. This is an asset
observation, not evidence about the language of an encrypted message.

ExactASCII!Fi,!FI,Fi!,FI!,FI358 and the whole-word locale spellings
fi_FI,fi-FI,Finnish,Suomi have no matches in5590selected WAK text members or
the13loose localization files. Native NUL-delimited marker/locale tokens have
no matches in the development executable and one fi byte hit in release.
No authored interface consuming the proposed marker was identified.

## The apparent native fi hit

Release file offset2710689, VA0x6968a1, contains bytes66 69 surrounded byNULs.
It lies in executable.text. At aligned fileoffset2710688, the complete32-bit
little-endian word is0x00696600. Six preceding and two following aligned words
are also addresses inside.text, increasing by0x12each. Thus this bounded
context is a numeric address sequence, not evidence of a language literal.
No executed dispatch role or formal control-flow classification is claimed.
Exact context and every word retained in fi_hit_context.json.

## Scope

The WAK has14745entries; all index records were parsed, but only declared
text extensions were queried. Binary images/compressed data, other suffixes,
UTF16 variants and constructed/runtime strings were outside the lookup. The
localization folder is LOOSE outside WAK and was checked separately; looking
only in the archive would have missed it.

Native search means exactNUL-delimited ASCII byte tokens, not complete native
language/dataflow analysis. Absence of these tokens cannot refute offline
metadata creation, a private generator, an encoded string, a Finnish text or
the proposed Fi interpretation. The source question is unresolved beyond this
bounded lack of an identified consumer. No new marker key or body rule follows.

All fixed positive source-read controls pass: both known native save literals
are recovered in both executables, en.xml is parsed, and both CSV headers
contain en. Producer checks a synthetic marker and NUL boundary; the independent
audit checks every marker form and positive/negative boundary fixtures after
target acquisition. These are mechanics checks, not statistical controls.

Independent checker rereads/hashes the source files, parses WAK with stream
integers instead of struct index offsets, enumerates matches with regex versus
bytes.find, compares all selected records/XML/CSV metadata/native hits, and
reconstructs PE sections and the aligned numeric context. Fresh auditPASS.
No game, foreign code, save, setting or source file was executed or modified.
All source caps respected; nothing silently truncated. Installed build/creator
authenticity not newly established.

Full1036 analysis corpus hash/count checked but UNUSED in this source-only
lookup. Exact input/member/executable/code/plan/context hashes in result.json,
fi_hit_context.json and audit.json. Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/marker_locale_assets/run.py
uv.exe run --no-project python -X utf8 -B experiments/marker_locale_assets/check.py
```

Result SHA25654fcbf1ae8fa5c9cfc58b767d96db97888a81de12b94fbb88255a37eaf5bf3fd.
No recovered plaintext, cipher, language or key; Eyes remains unsolved.
