# N74 — altar notes do not establish “No More Shuffle” or a missing-A alphabet

**The linked source is a qualified community reconstruction, not a decoded
Eyes instruction or a 25-letter alphabet.** Its proposed `BDMAGICK` prefix
contains A. Even a conventional keyed alphabet built from `BDMGICK` would still
contain all 26 letters, with A moved into the appended unused letters.
No Eyes mechanism/key, independently meaningful plaintext or creator attribution
is recovered. The source audit passes its scope; the original extraction
command's console-encoding failure remains preserved.

## What the document actually distinguishes

The GoogleDoc *The Trailer Altar Mystery* credits .gonzo., names community
collaborators and self-dates an update to 3 July 2023. These are hosted document
labels, not independent author/event authentication. All 129 HTML blocks
(58 nonempty) and the full TXT export were reviewed. `claims.json` records nine
bounded findings, full qualifying block references and interpretation limits.
`Pnnn` below denotes a zero-based **document HTML block**, not a cipher position.

| Evidence stage | Document evidence | Consequence / boundary |
|---|---|---|
| Partial rune transcription | P047/P051/P053 first give `B D ? ? ? ? ? ? - E F H J L N O P`; the outer bars are ignored and possibly colons. | Six letters and the central mark are not independently translated at this stage. Seventeen displayed positions do not specify a 25-letter plaintext inventory. |
| Central symbol | P055 says **“I imagined”** an enlarged rune and **“my imagination arrived”** at a resemblance to No More Shuffle. P077 says **“If it is”** that symbol. | This is explicitly a hypothesis, not an authenticated shuffle instruction or a decoded central A. |
| Alphabet completion | P057 conditionally fills missing A–P letters; P059 gives `BDACGIKM`; P071–P075 motivate `BDMAGICK` through an anagram/keyphrase argument. | This is a reconstruction, not an independent glyph-to-Latin proof. The proposed prefix itself includes A. |
| Meaning | P090: **“We do not know for sure”**, and meaning may be **“purely circumstantial.”** | The later confident-looking “must spell” wording cannot be quoted without these limits. |
| Reported developer conversation | P086 reports asking Hempuli, then lists alternatives including forgetting or being unprepared. | No original recording/message was inspected. The anecdote neither identifies nor excludes an Eyes creator. |
| Later Magick Bagel interpretation | P118/P120 explicitly say the intended reading is doubtful and needs more analysis. | No code, key or plaintext is adopted from this interpretation. |

The document's `bad magick` example explicitly chooses which duplicate A to
delete. Deleting one occurrence in a keyphrase is not deleting the letter from
the final alphabet. The proposal does not provide a proven connection from this
separate altar artifact to the Eyes' canonical numeric symbols, the first-quin
tag interpretation, or a missing letter in Eyes plaintext.

## Literal keyed-alphabet check — not a Noita key assumption

Under the ordinary construction “deduplicate the supplied key, then append the
unused A–Z letters in order”:

| Literal supplied key | Resulting alphabet | Length | A offset (zero-based in this illustrative string) |
|---|---|---:|---:|
| `BDMAGICK` | `BDMAGICKEFHJLNOPQRSTUVWXYZ` | 26 | 3 |
| `BDMGICK` | `BDMGICKAEFHJLNOPQRSTUVWXYZ` | 26 | 7 |

Every A–Z letter occurs exactly once in both. Thus removing A from a **key
prefix** does not remove it from that **alphabet**. This is source-independent
arithmetic on a conventional construction; it does not establish that either
key, that construction or any Latin alphabet was used for Eyes. It also does
not settle unknown glyph assignments in the altar image.

## Imagery and original-source chain

Before viewing pixels, `selection.json` fixes images 4 and 5: the first two
images in the translation/inventory section, skipping the cover and Context
spawning/activation screenshots. The export embeds 17 passive images. All
17 were byte-verified, but only these two were visually inspected:

- `assets/image004.png`, 459x158, SHA256
  `be64c4aff02c095535bac15d0e5b9da0e3bb30a1c79d8aaa0725eb6286584566`:
  a green rune strip on a stone structure. No unsupported six-letter mapping
  or central-symbol identity is assigned from this crop.
- `assets/image005.png`, 800x225, SHA256
  `572b325b57507a62f2ab1f4f45ca1b147ebf5717fee2162df79997c905b96e73`:
  an annotated reference chart labeled UPPERCASE/LOWERCASE/NUMBERS/PUNCT./SYMBOLS,
  with A–Z/a–z labels including A. This is the document's legend, not an
  authenticated game-font extraction or a recovered Eyes alphabet.

The other 15 images remain retained but uninspected. Embedded/cropped/annotated
document pixels do not by themselves authenticate original trailer/build
fidelity. The legend's labels are not independent proof of the proposed mapping.

The only two non-community upstream links are explicit trailer references.
`FOLLOWUP.md` freezes their URLs and reasons before acquisition. Their hosted
metadata is accessible:

| Page | Hosted title / author | Hosted publication metadata |
|---|---|---|
| `youtube.com/watch?v=ZBLoffoZLH8` | Noita - Reveal Trailer (Out now!) / Nolla Games | `2017-07-24T07:36:20-07:00`, duration 1m16s |
| `youtube.com/watch?v=mFKpfpwgTDs` | Noita - E3 2018 trailer (Out Now!) / Nolla Games | `2018-06-11T16:23:41-07:00`, duration 1m1s |

Both pages list the same `@nollagames9157` channel path. This corroborates the
hosted reference metadata under ordinary HTTPS/hosting trust, not developer
intent or image fidelity. No original video was downloaded, played or compared
frame-by-frame, and no image is promoted to an authenticated Eyes key source.

## Budget, preserved failure and independent audit

All four frozen application GET attempts succeed with HTTP200: TXT export,
HTML export, and two trailer pages. Total archived body bytes: **3,274,472**.
Normal Windows HTTPS validation, no login, search, TLS bypass, alternative URL,
retry or external script execution. Redirects are not counted as additional
explicit application requests. The HTML export was plain HTML with embedded
base64 images, **not ZIP**; no ZIP extraction branch was exercised or claimed
independently replayed.

The original `prepare.py` command exited **1** in its final image-context console
listing: Windows cp1252 could not encode U+0663 at image14. Before that print,
it had written the complete block/image extraction and readable text. The
original script and outputs are unchanged. `extraction_failure.json` preserves
the exact error and boundary. A **separate read-only `inspect.py` command with
`-X utf8` succeeds**; it does not rerun or overwrite the failed extractor.
The original execution is not relabeled a success.

Standalone `check.py` imports neither extractor nor metadata/index preparer.
It independently:

- binds all four receipts/URLs/statuses/body lengths/hashes and the frozen
  follow-up, selection, claim, failure and code artifacts;
- parses all 129 paragraph/heading blocks by a separate regex route and checks
  each nonempty block sequentially against the independent TXT export;
- decodes and byte-matches every embedded image, its safe asset path/hash,
  source block and nearby context; verifies selected PNG dimensions/selection;
- reconstructs readable block output, links, all selected hosted metadata,
  nine reviewed claims and mandatory surrounding qualifications;
- constructs both illustrative keyed alphabets separately and checks all
  26 distinct letters/A positions;
- rejects six real damaged artifacts: bad body hash, invented quote, cropped
  qualification, hypothesis promoted to observation, missing-A-key promoted to
  missing alphabet, and document pixels promoted to an authenticated Eyes key.

The independent audit passes the **saved extraction and source/context scope**.
It does not prove a rune mapping, original frame or creator identity, historical
intent, Eyes mechanism/meaning, or the manually reviewed visual judgments by
independent human replication. It also does not prove that the original
extractor command completed successfully. No audit failure or source replacement
occurs. No cipher-corpus cell, language/seed/key optimizer or plaintext fit is run.

## Commands and bindings

Recorded commands (the original prepare command is explicitly a failed command):

```text
pwsh -NoProfile -File experiments/trailer_altar_sources/acquire.ps1
uv run --no-project python -B experiments/trailer_altar_sources/prepare.py
uv run --no-project python -X utf8 -B experiments/trailer_altar_sources/inspect.py
pwsh -NoProfile -File experiments/trailer_altar_sources/followup.ps1
uv run --no-project python -X utf8 -B experiments/trailer_altar_sources/finish.py
uv run --no-project python -X utf8 -B experiments/trailer_altar_sources/check.py
uv run --no-project python -B verify.py
```

Writers refuse overwrites. The index retains audit-pending status; the separate
audit records verification. Original anonymous response headers/bodies and
all 17 assets remain byte-preserved. No key exists to hash. Source paragraph,
image and illustrative-alphabet offsets are not ciphertext coordinates.

| Artifact | SHA256 |
|---|---|
| `PROTOCOL.md` | `6dd5e7f3c5d800779ea34588141ba20fdc07277780d0c954c10ce3ae9c170d04` |
| `claims.json` | `a07511bbb74974706c5304422ea98a970698e7b3cd553c2539b06f134f1c35ca` |
| `selection.json` | `3bbecc5a03ee0a8d1b241d0a7d2e066f9585d43e8845c6f702129c907aff473f` |
| `prepare.py` (original failed command) | `de38ae0e124d4601d96ef969673b0fd49512b37f67508829ccaac70eeffa4aab` |
| `check.py` | `71b4f8e15678ff4b096f214cbff545668b980aa66f2cbdd385254ff8fcea9914` |
| `results/trailer_altar_sources_receipt.json` | `f51b938826bf1e94a4203bdb3e56d9152f147c4b69d261f3be3d105262f2d9ae` |
| `results/trailer_altar_sources_followup_receipt.json` | `9991692c779329161bac65e86c7ff6fb0194dfe08543b5093b77d559eb454f6a` |
| `results/trailer_altar_sources_extraction.json` | `c9828c76f6505b333ab9fd918cb8b6dc8ae0067d77b87097250f1efa2fef4c05` |
| `results/trailer_altar_sources.json` | `06c7a181072c42d60b3425ae0ee278d041089868022897f47621ed50dd19e8ab` |
| `results/trailer_altar_sources_audit.json` | `e9ecf7764c802b8857b7112354d8aad0ff1f33a1fa62770dcc802c93d9b53aee` |

Code/source paths without a prefix are relative to
`experiments/trailer_altar_sources/`. The index pins every acquisition,
extraction, reporting, claim/audit dependency and asset. The canonical corpus
remains `data/corpus.json`, full1,036/SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`,
with zero-based/header-inclusive/half-open cipher coordinates. It is not
substituted by altar imagery or analyzed by N74. No historical holdout, broad
Noita absence proof, OS change, old-code execution, commit or push is claimed.

## Remaining full objective

The source removes an unjustified premise: a missing A in a possible keyphrase
is not a missing A in a standard keyed alphabet. It does not prove the actual
alphabet, the center glyph, a No More Shuffle instruction or a 25-letter Eyes
language. N73's undefined75percent lead remains undefined, not refuted by this
source review. No actual complete mechanism/key, independently meaningful
all-nine plaintext or independently distinguishing validation has been achieved.
The full goal stays active; the completed source audit is not its completion.

After the reviewed ledger-only manifest update, baseline verification passes
14 tests, 24 hash-pinned files and 88 scoped ledger entries. It verifies baseline
consistency, not every historical report or a decryption.
