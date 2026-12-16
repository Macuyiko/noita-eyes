# N146: exact Finnish Grimm source / endpoint-rank test

Unsolved. No mechanism, key, plaintext or language is established.

All 15,561,410 complete source windows failed necessary repeated-rank
constraints. There were 794 prefix-compatible windows; none remained compatible
with its complete panel. This excludes only the selected source and two
normalizations under the specified endpoint-rank model, for either first-symbol
regime. It does not exclude Snow White, Finnish, or other ciphers generally.

Source: [Gutenberg 45046](https://www.gutenberg.org/ebooks/45046), Grimm's
*Koti-satuja Lapsille ja Nuorisolle*, Finnish translation J. A. Hahnsson,
K. E. Holm, Helsinki, 1876, including Lumikki. The downloaded current transcription
is not authenticated as the edition available to the puzzle's author. All text
between Gutenberg START/END markers was retained, including front matter and
other tales. The pre-acquisition amendment selected this collection and raised
the acquisition cap before download or matching; the original protocol remains.

Model-conditional deduction: a repeated emitted card's pre-update move-to-front
rank equals the number of distinct other cards since its previous occurrence.
Thus equal known ranks require equal plaintext characters, independently of the
initial 83-card permutation and arbitrary fixed rank-to-character map. Moving to
back is equivalent by rank reversal. First occurrences remain unconstrained.
Failure of these necessary conditions excludes every initial key for that
particular candidate passage and model; passing would establish compatibility
only, not a key. No joint panel-to-source assignment was attempted.

The two frozen normalizations retain lowercase NFC a-z/äöå, either deleting
other characters or collapsing their runs to a space. Both ordinary first
symbols and explicitly discarded first symbols with reset body state were
tested. Full data/corpus.json contains all 1036 symbols. Cipher positions are
zero-based, header-inclusive, half-open; source starts index normalized text.
Prefix cut is floor(2*n/3), followed by 348 suffix cells across nine panels.
All actual data were previously exposed; these splits are retrospective.
Each prefix survivor's partial rank map was frozen before suffix forecasts;
unmapped ranks and first appearances remain UNKNOWN, not rejection evidence.
Complete-window rejection certificates are separate from those forecasts.

Independent check.py regenerated source normalization, distinct-since-repeat
ranks, every first-conflict certificate at all 15,561,410 starts, all 794
prefix-survivor forecasts and full conflicts. It checked 81,662 small physical
fixtures / 174,436 repeat events, 3,840 tiny initial keys and 16 fresh supplied-key
plants (16,576 full cells). Their suffix forecasts had 1,274 correct, zero wrong,
4,294 unknown cells. These are supplied-key mechanical checks, not blind recovery.
Sixteen global raw renamings preserve these ranks exactly; equal-budget scans
gave identical results. They are equivalent controls, not independent negatives
or a p-value. Three damaged rank/count/conflict artifacts were rejected.

The checker initially stopped before analysis because `utf8-sig` is not a valid
Python encoding alias. Replacing it with `utf-8-sig` fixed execution; no source,
model, constraints, producer output or evaluation rule changed. See RUN_STATE.md.

Exact input, source, normalized text, protocol, code, key and certificate hashes
are in source_receipt.json, preflight.json, report.json and audit.json. Corpus
SHA256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw source SHA256: b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2.

Next evidence needed: an independently motivated different mechanism or original
construction evidence. Adding source editions or text repairs after this failure
would require a new protocol and ledger entry.
