# N72 — RS02 supplies verified code leads, not a cipher construction

**The concrete cited code leads check out, with qualifications. No Eyes
mechanism, key, language or creator authentication is obtained.** Both
user-provided RS02 documents remain unchanged. Their broader other-lab cipher
premises are not inherited.

The cited E: workspace was unavailable: three exact read-only source attempts
returned `File not found`. A separate explicit public-source acquisition resolves
the four cited GitHub commit prefixes and archives five files under full commit
URLs. The missing local paths are not silently restored or treated as evidence.

## Verified source-level facts and limits

| Lead | Primary source checked | Outcome and boundary |
|---|---|---|
| CardCreator double shuffle | `Source/deckviewer_app.cpp:146–178` | CSV count expansion followed by **two `std::random_shuffle` calls**. This does not fix the C++ library's default random-source/shuffle implementation, initial 83-card composition, seed, or encryption update. In particular, a library shuffle is not a direct call to the inspected Park–Miller wrapper. |
| MemoBinTester card-position code | `source/main.cpp:30–70,102–180` | Boolean features packed with weights **1/2/4**; indices wrap by **loaded deck size**, not a hardcoded 52. Triple positions are searched for zero duplicates over **eight shifts**. It loads `mnemonica.txt`, but this budget did not retrieve that file: its length/content/Tamariz identification remain unverified here. Eight 3-bit codes do not identify all 52 positions globally. The single-swap outer loop is commented out. |
| CardBackGenerator triangle rows | `Source/procedural_triangles.cpp:86–206` | Rows outside columns, two triangles per cell, optional half-width shift on even rows. A local `CLGMRandom` is seeded from config, with UI default 1234. This is decorative geometry/color code, not authentication of Noita grouping or an alternate analysis corpus. |
| poro PRNG and integer draw | `random.cpp:72–137`, `random.h:138–179` | Park–Miller-style Schrage updates with 16807/127773/2836/2147483647. Optional macro paths and `high-low+1` scaling are present; the default source branch routes `Random` to `Global_LGMRandom`. External build defines and runtime behavior were not checked. |
| poro seeds and fast recurrence | `random.cpp:33–59,109–120`, `random.h:187–224` | Time-based initialization and an explicit one-integer override seed all three generators. `seed ^ 13 - 1` parses as `seed ^ 12`. The fast recurrence uses signed `int`: exact wraparound behavior is compiler/target dependent, not a portable C++ guarantee. None shows an Eyes seed or cipher use. |

The reports are useful for forming bounded, conditional experiments, especially
because the shuffle and local generator calls can now be distinguished. They
do not yet provide a reproducible `seed -> initial deck -> encrypt` pipeline.
Brute-forcing small seeds without the missing update and library semantics would
add assumptions, not test an established historical construction.

No proposed `83 = tag/payload` interpretation, ASCII alphabet, Finnish language,
specific shuffle, reset policy, rare-event trigger or deck update is established
by these sources. Other-lab statements such as “fresh key-defined state per
message” being proven, all position schedules being excluded, or a rare-event
deck model being the leading class are not results of this repository. The
RS02 references to 145 packed constants are not adopted over the local N11/N12
150-word serialization record. Broad absence/history claims over 23 repositories
were not re-audited from only five files. Copyright and hosted commit-author
metadata do not authenticate who constructed the Eyes puzzle.

## Acquisition and verification

Four commit-resolution GETs plus five raw-file GETs: **nine explicit requests,
all HTTP200, 92,598 archived bytes**. No search, clone, login, TLS bypass, retry,
external code execution or import occurred. Ordinary Windows HTTPS validation
was used. Exact original response bytes, status, headers, URLs, full commit IDs,
SHA256 and locally computed Git blob SHA1 are retained. Blob hashes were **not**
independently checked through a complete Git tree; the trust boundary is content
served by GitHub under the resolved commit URL.

| Repository | Resolved commit |
|---|---|
| CardCreator | `9a141ccd9e76a3e49d8fc42cc8deaffed3d3eb39` |
| MemoBinTester | `f0b8570541acefd1038e33fee57b3a3ec5d8187f` |
| CardBackGenerator | `02f7bf1252ae0e3702ec9c15f052fc3310239ba4` |
| poro | `70162aca06ca5a1d4f92b8d01728e1764e4c6873` |

`claims.json` records six reviewed claims, literal bounded source contexts,
one-based inclusive source-line intervals and explicit limitations. The checker
imports no acquirer/preparer and performs no network request. It binds both
RS02 documents, receipt/code/claim hashes, all nine body lengths/hashes, commit
resolution and source URLs, metadata, five file line counts and computed blob
hashes, and every literal context needle. Six actual damaged artifacts are
rejected: bad body hash, wrong source ID, invented quote, invented cipher
constraint, unsupported creator authentication and inherited model premise.
These guards check reviewed boundaries, not historical intent or semantics.
This is separate same-agent code, not independent human source/authorship review.

No execution or audit failure occurred. The earlier missing E: paths remain a
preserved access limitation explicitly resolved by public source acquisition,
not by executing or importing the other workspace. No usable Noita construction
constraint is admitted; zero corpus cells, language/key/seed fits or plaintexts
are analyzed. No absence-of-cipher or whole-repository conclusion is inferred.

## Artifacts and commands

| Artifact | SHA256 |
|---|---|
| `docs/RS02_creator_code_poro.md` | `82fc126ece4d0182f3a7a56ff4a271721a57db5bc04e60f090ef76f0e40ce839` |
| `docs/RS02_creator_code_other.md` | `15e794ea35d6d0d40559fb8b6624d634438a9302ca3211baf693254f15f6d7d9` |
| `experiments/rs02_code_sources/PROTOCOL.md` | `6b67366e75d365c5395f327b7c34b62cc6eb59aad97e735c65632f3a8822310a` |
| `experiments/rs02_code_sources/claims.json` | `0edc70166e1bbcac77538aa231c644fa83f2dd1f09bfc48a099747e75e4bd382` |
| `results/rs02_code_sources_receipt.json` | `f24fc29e43002811c314c8885b8746d4f010749ca8427ab753ac6719543a24dc` |
| `results/rs02_code_sources.json` | `7da04280ac5d14990518695cefc8bcd4a015f2f3c067e96a155fcb6ae93d3677` |
| `results/rs02_code_sources_audit.json` | `c7e98603f709c90ec5cb74478b5c3f194b846aa1f62711de16d86d19f9c2b45c` |

The source index pins every acquired body and all preparation/audit code. Writers
refuse overwrite; no key exists to hash. Original source licenses/notices remain
in the unaltered cached files.

```text
pwsh -NoProfile -File experiments/rs02_code_sources/acquire.ps1
uv run --no-project python -B experiments/rs02_code_sources/prepare.py
uv run --no-project python -B experiments/rs02_code_sources/check.py
uv run --no-project python -B verify.py
```

The canonical corpus remains `data/corpus.json`, 1,036 symbols, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Cipher positions remain zero-based/header-inclusive/half-open; source line
intervals above are not cipher coordinates. No historical holdout, full solution,
authenticated creator, mechanism/key or independently meaningful plaintext is
claimed. The full goal remains active. The user's subsequent community
first-quinary-digit/tag lead requires a separate numeric projection audit;
it is not evidence supplied by these source files.

After the reviewed ledger-only manifest update, baseline verification passes
14 tests, 24 pinned files and 86 scoped ledger entries. That is baseline
consistency, not a cipher or authorship finding.
