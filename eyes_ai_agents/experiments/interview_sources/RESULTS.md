# N64 — original interview metadata recovered, no usable Eyes constraint

**No mechanism, key, plaintext, language or authenticated construction hint
recovered.** The specific N51 interview access gap is partially resolved:
the original Eggplant episode page and feed are now saved and inspected. They
provide episode metadata, not the unheard dialogue. Two original published
interviews cover general game design, not an identified Eyes construction.

## Evidence and remaining limits

| Sources | Verified hosted content | Boundary |
|---|---|---|
| A01 / A06 | Same original Eggplant URL: Python TLS validation fails; Windows/.NET default certificate validation succeeds. | Both attempts count. No certificate override/TLS disabling; original N51 and new A01 failures remain unchanged. |
| A06 / A07 | Host page and selected feed item name Petri Purho/Olli Harjola, date 29 May 2020, ID 14623841, duration 02:01:21 and an audio URL. | One episode/source chain. No transcript field/link in this selected feed item. Description/topic links are not developer dialogue or cipher hints. Audio not downloaded or heard. |
| A08 | Original linked Libsyn embed is a JavaScript shell. | No captions/transcript/dialogue recovered; scripts not run. This does not prove no transcript exists elsewhere. |
| A03 | Game Developer's original attributed interview with Petri, March 2019. | General simulation/engine/design discussion. No Eyes-specific construction passage identified; affiliation does not authenticate Eyes authorship. |
| A04 | GamesIndustry's original attributed interview, 22 February 2019. | General game history/design. Remarks about understanding systems do not establish a key-source, algorithm or self-containedness constraint. |
| A02 | Reddit HTTP200 returns a JavaScript challenge. | Not the linked discussion or developer answers. |
| A05 / A10 | ResearchGate metadata request and ordinary public Reddit AMA JSON request return403. | Neither the study nor AMA answers inspected. Failures remain UNKNOWN, not disproof. |
| A09 | Wiki interview index, including an original 2019 AMA URL and a published March2021 Arvi Q&A document link. | Secondary citation index only. The Q&A document is an explicit uninspected next lead, not an authenticated quote or constraint. |

Ten reviewed claims admit **zero usable Eyes constraints**. No language prior,
plaintext crib, magic/card/deck mechanism, authorial constraint or cipher exclusion
is inferred. Original publisher attribution uses ordinary HTTPS/publisher trust;
no audio transcription or independent human authentication is claimed.

The original Arvi document URL is retained in `claims.json`. Its linked body and
attribution were not acquired within this experiment. Any follow-up requires a
separate frozen record; N64's ten-acquisition budget is exhausted.

## Exact accounting and offline audit

- Four frozen searches executed, no extra queries. `discovery.json` records
  relevant leads/selections, not complete search-index exports or exhaustive search.
- Ten explicit GET attempts: seven200, two403, one TLS failure; nine complete
  bodies totaling 2,358,841 bytes. Automatic redirects are recorded, not separate
  confirmations. No audio/video, login, challenge execution, private access,
  certificate bypass, external script execution or contacting people.
- Full feed bytes are preserved; only the selected Noita Part5 item's metadata
  is evaluated. Other feed episodes are not independent inspected sources.
- Seven reviewed provenance groups are **not seven confirmations**. In particular,
  A01/A06/A07/A08 concern one episode, and the repeated description adds no
  independent developer evidence. Source standards are identical for favorable
  and unfavorable claims; access failure does not refute either.
- Offline checks cover receipts/code/protocol/discovery hashes, every body
  hash/size/status/URL, nine quotations with surrounding-context intervals/hashes,
  selected RSS identity/date/duration, source grouping, all ten classifications,
  the exact uninspected Q&A link and preservation of N51's original failed request.
- Two synthetic extraction/admission checks and eight negatives cover wrong hash,
  invented quote, missing context, speaker/subject confusion, duplicated
  independence, description-as-dialogue and UNKNOWN-as-exclusion. They test
  extraction/scope machinery, not automated historical intent or meaning recovery.

### Original checker failure preserved

`check.py` originally exits1 on C03: stripping inline HTML tags inserts whitespace
between an italicized game title and its final period, so the exact quotation
does not match the normalized text. Original checker and claims remain byte-
unchanged; `AUDIT_FAILURE.json` preserves the command, hashes and failure.

The separate `check_resolved.py` explicitly removes whitespace before punctuation
and runs the original audit logic under that normalizer. All nine quotations and
eight negatives pass. `interview_sources_resolution.json` binds the exact
substitution, original failure, checker, claims and completed audit. This is an
explicit extraction resolution, **not a pass of the original checker** or a new
source/claim/constraint. No post-outcome source is replaced.

Bindings:

- Completed resolved audit: `43a3d81e1f74a3ff703c7368d909f9202ae78b196e0c023b6463c37026b1ab0b`.
- Explicit resolution: `538ef9b60f128361f0f94722ef3f69067ff8380fe9884341e5ba7a8bdebcaa94`.
- Corpus unchanged: `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Four exact receipt hashes, original source bodies, code and claims are bound
  by the completed artifacts. Cached server dates are not new dialogue dates.

Quotation intervals are normalized-source-text character coordinates, not
original byte offsets or ciphertext positions. Same-agent separate code is not
independent human review. Reviewed classification assertions do not establish
remote truth, complete quote genealogy or author authenticity automatically.

```text
uv run --no-project python -B experiments/interview_sources/check_resolved.py
uv run --no-project python -B verify.py
```

Original writers refuse overwrites; do not rerun acquisitions or auditors over
their existing artifacts. No corpus cells are evaluated or fitted in N64;
all1,036 canonical cells remain the sole analysis corpus, zero-based/header-
inclusive/half-open. All previous target data are exposed; no ciphertext holdout
or predictive claim is made.

After the reviewed ledger-only manifest update, baseline verification passes
14 tests, 24 pinned files and 78 scoped ledger entries; it is not decryption.

## Full-goal audit

Actual complete mechanism/key: **not recovered**. Meaningful all-nine plaintext:
**not established**. Independent distinguishing solution validation: **not
achieved**. Documentary access and green audits do not replace those deliverables.
The complete solving goal stays active, with no overall research blocker.
