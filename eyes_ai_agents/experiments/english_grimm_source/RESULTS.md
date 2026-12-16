# One English Grimm collection: no endpoint-rank or restored-omission source match

**No candidate plaintext or key survived.** The fixed English Gutenberg2591
collection supplies no complete body passage for any of the nine panels under
either necessary condition. Letters-only, spaced-letter and punctuation/digit-
retaining profiles all give zero survivors.

| Profile | Source characters | Complete passage starts over9panels, per model | Endpoint-rank survivors | Omission survivors |
|---|---:|---:|---:|---:|
| lowercase ASCIIletters | 396431 | 3566861 | 0 | 0 |
| same letters and collapsed spaces | 498544 | 4485878 | 0 | 0 |
| lowercase NFC text, whitespace collapsed, punctuation/digits retained | 518661 | 4666931 | 0 | 0 |

There are54panel/profile/model scans and25,439,340model-window checks. Each
source window is tested under both mechanisms; these overlapping checks are
not independent replications or statistical evidence. Every rejected actual
window has a concrete witness in the saved certificate vectors. No timeout,
source join, shared initial-key fit or heuristic convergence is used to reject.

## Source choice and limits

[Gutenberg2591](https://www.gutenberg.org/ebooks/2591) is the one selected English
*Grimms' Fairy Tales* collection. Its catalog lists English language and the
Snowdrop tale. This candidate was fixed before acquisition/matching, motivated
by the historical lumikki/Snow White discussion without assuming Finnish
plaintext. It is not an established source, language or key, and the hash
discussion itself is not proof of such a connection.

All text between Gutenberg START/END markers was retained, including contents
and front matter. No individual tale, passage, word repair, revised edition,
other collection, reordered source or mixed normalization was selected after
the outcome. The cached current transcription is not authenticated as the
version the puzzle author could have used. Other sources/formats and variable-
length encodings remain outside this result. Neither English nor Grimm's tales
in general is excluded.

Raw downloaded source SHA256
`377ebb8ca06cd8bc0b1015ddb54766c44f50dece731c53bb030f1cc00f54092a`.
Official URL, redirect, status, retrieval time/size/hash are in source_receipt.json;
each normalized text has its own retained file/hash. The English transcription
was newly acquired here, but the target corpus and prior source discussion
were already exposed. This is a retrospective known-source attack, not a blind
source discovery, unseen evaluation split or plaintext forecast.

## Two conditions, both allow homophones and arbitrary initial orders

For pure move-to-front selection, a repeated emitted card's pre-update rank
equals the number of distinct other cards emitted since its previous use.
The initial83-card order no longer affects that rank. A fixed homophonic
rank-to-character map must therefore decode equal known ranks equally. For
move-to-back, the known rank is the complement82-rank, giving the same equality
conditions under an arbitrary unknown character map. First appearances remain
unconstrained. No numeric initial order or26-letter cap is assumed.

For the restored-order previous-output omission rule, N273's lemma gives
each current label at most two decoded characters: removing one predecessor
can change its slot only from i to i-1. Homophones are allowed. Any three equal
cipher labels requiring three distinct source characters disprove that source
window for every fixed order/rank map. Passing this bound would not establish
a key. N156/N242's failed blind recovery is not used as an exclusion.

All1036solecorpus cells are loaded/hash-checked. The explicit1027payload cells
raw[1:n] align to source_start; nine first cells are unmodeled. Ignored metadata,
arbitrary body-initial order/state or tails of longer ordinary-first passages
are permitted by this relaxation. No common panel reset, first-header reading,
plaintext alignment between windows or input-unit cardinality is inferred.
Raw coordinates remain zero-based, header-inclusive, half-open; source starts
index normalized text separately. Constraints use payload index raw-1.

## Recovery and independent audit

Before actual matching, six fresh supplied keys encode fixed-seed excerpts of
each source profile under each mechanism into all nine full panel shapes.
All54true payload starts are retained. The keys support every character in
their chosen source excerpts, including punctuation/digits where present.
No source character is dropped to make a fixture encode. These check known-key
compatibility recovery, not blind unknown-key or unique-plaintext recovery.
Short known-rank/two-reading sanity cases also pass.

The independent audit regenerates all normalized texts from raw bytes, checks
every actual witness vector and direct source-character contradiction, and
would validate survivors by complete rank/label character sets. It computes
known ranks by distinct-since-last occurrence, rather than producer recent-card
list indexing. It physically replays all six supplied keys using independent
list/threshold formulations and verifies each true start plus stored fixture
survivors; exhaustive rejection-witness coverage is claimed for actual scans.
NumPy2.5.4 is shared array infrastructure. No game/remote code or old solver
framework is executed. The small current N273 two-reading helper is reused as
an explicitly hash-bound dependency, not as an inherited source result.

Certificate files are gzip little-endian uint16 vectors: index=source_start,
0=survivor, otherwise1-basedconstraint index. Endpoint constraints identify
equal known ranks at two payload positions with different source characters;
omission constraints identify three equal labels with three distinct source
characters. Source lengths, complete candidate ranges, certificate bytes and
all source/corpus/code/plan/fixture-key hashes are bound in result.json; the
fresh checker/result hashes are in audit.json. No actual key exists to hash.

```text
uv.exe run --no-project --with numpy==2.5.4 python -X utf8 -B experiments/english_grimm_source/check.py
```

Result SHA256 `ea88dd016231dfaa2009c41971ba22f5716d198a10186142a4f991faea0e671d`.
Fresh audit PASS. Close this source attempt; do not expand editions, source
languages, normalizers or mechanisms merely to obtain a surviving fragment.
The Noita Eyes mechanism, key, plaintext and language remain unestablished.
