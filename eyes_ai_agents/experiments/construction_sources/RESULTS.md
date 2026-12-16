# N51 — bounded source audit: no authenticated cipher constraint

**No mechanism, key, language or plaintext was recovered.** Eight frozen search
queries and all twelve permitted explicit acquisitions produced official
developer biographies and community source chains, but no accessible,
attributable original construction disclosure. This bounded outcome neither
disproves the alleged statements nor establishes that no useful clue exists.
The full solving objective remains active.

## Observations and claim classifications

`claims.json` separates hosted text, underlying claims and interpretations.
Sources were acquired on 29 October 2026; exact URLs, response headers, errors,
redirects, byte lengths and SHA256 digests are retained in the two receipts.

| Claims | Inspected evidence | Classification / boundary |
|---|---|---|
| C01–C02 | Official Noita presskit A02 and Nolla website A07 name Petri Purho, Olli Harjola and Arvi Teikari; Arvi is also known as Hempuli; Petri's biography mentions board games. | PRIMARY_TEXT/ARTIFACT for biography only. Does not authenticate Eye authorship, a Discord handle/role, a deck cipher or a language. |
| C03–C04 | GitHub A03 alleges that NollaArvi said “while Olli made the fungal shift and Petri did the eye symbol stuff,” on 2 April 2021. Its linked Discord URL A04 returns HTTP200 but only a JavaScript app shell. | Attribution remains SECONDARY_ONLY; the alleged original is PRIMARY_LINK_ONLY with message authentication UNKNOWN_UNAVAILABLE. Its author, role, date and surrounding conversation were not inspected. |
| C05 | PSE question119923 by codewarrior0 says developers confirmed a message. The page GET A05 returned403; the official public API A10 returned the question body. | SECONDARY_ONLY for underlying developer confirmation. An original community post is not the original developer statement. No developer citation accompanies that assertion. |
| C06 | API A12 recovers comment347926, by codewarrior0, 26 January 2024. It says “I also heard a reference to a quote from the devs saying something like \"everything you need to solve it is right here\" but I haven't been able to find the source.” | SECONDARY_ONLY. An explicitly approximate, unsourced recollection, not a verified self-containedness/key-source constraint. |
| C07 | Wiki A08 revision85553 says the Eyes are known to contain information but have yet to be solved; no original developer citation was located in the lead paragraph. | SECONDARY_ONLY, not independent confirmation of message content or a global unsolved proof. |
| C08 | Introductory community document A06 self-dates its substantial update to 25 March 2021, credits reverse engineering and provides Xkeeper's contact. It discusses transcription/rendering and hypotheses. | SECONDARY_ONLY for construction claims; no authenticated developer construction disclosure found in this inspected export. Plain-text export can lose hyperlinks. |
| C09 | Selected Eggplant interview-host page A09 failed TLS certificate verification. | UNKNOWN_UNAVAILABLE. No page body, audio, transcript or dialogue was inspected; discovery descriptions are not quotations. |
| C10 | API A10 reports zero answers; A11 returns items[] and has_morefalse. | PRIMARY_TEXT/ARTIFACT for this hosted-post snapshot only, not a global solution-status claim. |
| C11 | Comment347936 on 27 January 2024 links Hempuli's puzzle background but explicitly says “We don't know whether Hempuli created the eye puzzle.” | SECONDARY_ONLY for authorship. Official affiliation/alias does not resolve authorship or contradict a later unverified attribution. |

Counts: three primary-text/artifact claims limited to biographies/post status,
six secondary-only claims, one primary-link-only claim and one unavailable
claim. **Zero usable cipher constraints admitted.** These are classifications of
the inspected provenance, not declarations that secondary claims are false.

## Budget and access accounting

- All eight exact preregistered queries were executed; no additional search
  queries were added. `discovery.json` manually records relevant leads and
  selection reasons, not a complete verbatim search-engine export.
- A01 is a normalized web-tool presskit view, without archived exact response
  bytes. A02 repeats that page to preserve bytes; both count against budget but
  belong to one provenance chain.
- A02–A09 are eight GET attempts in the original receipt. Seven bodies were
  retained, including the403 challenge page. A09 has no body because TLS failed.
- A10–A12 are three additional GETs to Stack Exchange's official public API for
  the already-selected question, its answers and its question comments. All
  return200, no backoff/error, and has_morefalse. The eight comments are question
  comments, not an acquisition of every linked discussion or answer comment.
- Total: **12 explicit acquisitions, 10 archived bodies, 7 original offline
  readable views**. The three API bodies are original JSON; their selected text
  is independently parsed by the checker. Budget exhausted; no further requests.
- HTTP403, TLS failure and the Discord application shell remain preserved.
  No authentication/private API access, login bypass, TLS disabling, audio
  download or game-binary acquisition occurred. Source HTML/scripts were not run.

Official public API retrieval authenticates hosted community content within the
ordinary HTTPS/hosting trust model, not developer intent. The question and
comments identify CC BY-SA4.0; author/post/comment metadata remain in the original
JSON. Their underlying claims are not promoted merely because access succeeded.

## Interpretations not adopted

A03 labels its source “primary,” recommends promoting Petri authorship and
discusses Finnish/header/board-game implications. Those are the source's own
interpretations, not adopted results. No source-language prior, plaintext crib,
header meaning or deck restriction is inferred. Even an authenticated informal
authorship statement would not, by itself, identify a historical cipher.

Likewise, search aggregators' “confirmed” labels and contrary scratchpad opinions
are discovery leads only. Mirrors/copied claims do not count as independent
support. Official biographies are undated and partly stale release-era text;
they are not fresh Eye-puzzle status statements.

## Independent offline checks and binding

`check.py` independently reads cached bytes without importing either acquirer or
the readable-view generator. It performs no network request or cipher fit. It
checks both original receipt hashes; source/protocol/discovery hashes; ten body
hashes/lengths/statuses; all seven normalized views; query/acquisition accounting;
official biography cross-links; the Discord-shell limitation; Wiki revision;
API post/comment identity, timestamps, empty answers and pagination; and twelve
quotation/context matches across eleven classified claims.

Six negative fixtures reject a wrong source hash, an invented Discord quote,
missing context, accidental promotion of the attribution, an invented usable
cipher constraint and a missing claim. All pass. These are mechanical checks,
not a synthetic demonstration that a classifier can recover historical intent.
Expected classifications guard reviewed judgments; assertions cannot turn those
judgments into author authentication. This is a separate same-agent
implementation, **not independent human review**.

Quoted intervals in the audit are normalized-text character intervals, explicitly
not original-byte offsets or ciphertext coordinates. The original complete body
bytes and hashes remain available for context. HTTPS identity, remote content
truthfulness, search-index coverage and unavailable originals remain limitations.

Bindings:

- Original receipt: `41530d14d70e09547ec3fb375e5aab3eb55b996892707eb6e4eba0357362c13e`.
- API receipt: `69a68276ee44c327862fa67adb0ed35e9e2e7e4b5675a45e5a4f3c87e21d0a47`.
- Offline audit: `40132b997bdac364c36274a8d98508a5a62f6207b604b726f9f07ad50988c8eb`.
- Full analysis corpus (unchanged): `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

No corpus cells were evaluated, transformed or fitted in N51. All prior target
data were exposed. The canonical corpus remains1036symbols with zero-based,
header-inclusive, half-open coordinates. No key exists to hash; no plaintext,
language fit, held-out prediction, cipher exclusion or statistical control rank
is claimed. Equal provenance standards, not fitted-model controls, apply to all
favorable/unfavorable source leads.

```text
uv run --no-project python -B experiments/construction_sources/check.py
uv run --no-project python -B verify.py
```

Acquisition/view scripts preserve originals by refusing overwrite; do not rerun
them to silently refresh sources. The checker accepts an existing audit only if
its full serialized content is identical. Source receipts preserve the original
retrieval state; this report does not repair the unavailable originals.

After the reviewed N51 ledger addition and ledger-only manifest update,
`verify.py` passes14tests,24hash-pinned files and65scoped ledger entries. This
verifies baseline consistency only, not a solution or historical author intent.

Historical mechanism/key, meaningful plaintext for all nine panels and
independently distinguishing solution validation remain unachieved. N50's
timeouts/coverage failure and original audit-path failure remain unchanged.
No overall research blocker follows from this bounded documentary result.
