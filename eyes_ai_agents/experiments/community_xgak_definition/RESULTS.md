# N358: original XGAK definition found; no specific Eyes encoder supplied

The bounded lookup reached Lymm's own public wiki. It specifies the general
GAK/XGAK framework, but the five viewed pages do not give a particular Eyes
shuffle recipe, key, alphabet or initialization policy. This does not establish
that no such recipe exists elsewhere or in the recent Discord conversation.
No source-generated key or actual cipher fit was attempted.

The important distinction is now tied to an original authored reference:

- [XGAK](https://github.com/Lymm37/eye-messages/wiki/Extended-Group-Autokey-(XGAK))
  assigns an update permutation and an output location to each input symbol.
  Different inputs can reuse an update while selecting different locations.
  It gives broad construction advice and a progressive-cipher example, not
  an identified83-card Eyes key. Its displayed edit date is Dec24,2025.
- [GAK](https://github.com/Lymm37/eye-messages/wiki/Group-Autokey-(GAK))
  defines the group/subgroup, input mapping, coset readout and cumulative state
  update. These specify a class; choosing the actual mappings is still required.
  Displayed edit date Dec6,2025.
- [Deck Cipher](https://github.com/Lymm37/eye-messages/wiki/Deck-Cipher)
  describes applying the input's position permutation and then reading the top
  card. It lists shuffle building blocks but no fixed Eyes parameters. Its
  sorted-initial-deck convention absorbs an initial ordering into label
  substitution; it does not establish that the observed numeric labels use
  that unknown substitution. Displayed edit date Nov13,2025.
- [Home](https://github.com/Lymm37/eye-messages/wiki)
  presents the group/deck approach conditionally, notes that the alphabet and
  language are unknown, and describes the wiki as unfinished. Its displayed
  edit date is Dec23,2025, not evidence of a newly specified2026encoder.
- [No Doubles](https://github.com/Lymm37/eye-messages/wiki/No-Doubles)
  discusses the absence of adjacent equal symbols and suitable generator
  choices. It does not identify which generators were actually used. Displayed
  edit date Nov9,2025. The local baseline already independently records the
  no-double observation; this page is not a new independent ciphertext source.

These definitions agree with N357's fixed-input(P,h)scope after accounting for
read-before/read-after convention. They do not authenticate N357's assumptions
as the actual Eyes mechanism, identify an input-to-category mapping, or make
the relaxed alignment path into a cipher key. The possible S83group label is
not an executable specification. No broad claims from secondary trackers
(language, plaintext identities, full-family exclusions) were inherited.

Budget: exactly four frozen queries, five distinct primary pages, six opening
requests because Deck Cipher was revisited to read its main text. Secondary
search results were pointers only. There was no repository-head refresh, raw
HTTP acquisition, source execution, login, Discord access, posting or contact.
The saved files are rendered web-tool text; hashes bind those returned strings,
not original server bytes, authenticated revisions or an entire repository.

One optional question asks whether the user already has a link or transition
rule for the specific recipe in the recent discussion. It does not ask for
developer provenance or block independent work. No answer was assumed from
elapsed time. The finite lookup is complete; no further broad source hunt is
justified by these general definitions.

The independent check verifies source URLs, displayed dates, cached text
anchors, content lengths/hashes and exact scope fields. This is a source-binding
and interpretation audit, not a cryptanalytic theorem or verification of all
claims in the wiki. The full sole1036-cell corpus hash/count is unchanged and
unused as target constraints. No masking, alternative corpus, key, plaintext,
language, statistical claim, calibration gate or forecast was introduced.

Receipt and checker hashes are recorded in check.json. The plan, exact queries,
source URLs, five cached tool responses and code/corpus hashes are retained.

Commands:

    uv run --no-project python -X utf8 -B experiments/community_xgak_definition/run.py
    uv run --no-project python -X utf8 -B experiments/community_xgak_definition/check.py
    uv run --no-project python -X utf8 -B verify.py
