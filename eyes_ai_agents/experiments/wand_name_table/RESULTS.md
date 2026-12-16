# N144: installed wand naming code contains an exact83-entry ordered list

Verified three identical literal gun_names tables, each83distinct ASCII strings,
in the hash-pinned installed data.wak. Their declared order is nonalphabetic.
The ordered-list SHA256 is0f90db18bc3a752edf8812c3dfd6c470479a3936a97d0fd2a72e15ebd5a37410.
This confirms a concrete authored83entrylist in installed game source. It does
NOT identify an Eyes alphabet, initial deck, plaintext, cipher key or developer
hint; the original construction-era existence/order is not authenticated.

Verified locations (Lua lines one-based; source spans/offsets separately recorded):

| Archive member under data/scripts/gun/procedural/ | Table line | Name-prefix use line | Source status |
|---|---:|---:|---|
| gun_procedural.lua |312|717|Use line is commented out|
| gun_procedural_better.lua |122|531|Use line is not line-commented|
| gun_utilities.lua |9|58|Use line is not line-commented|

The use text selects a random entry from1through#gun_names and prefixes it to
an existing UI name. This is a source observation, not proof that these functions
run on a particular game path or that there are no other runtime mutations.
No Lua/game code was executed. Comments must not be described as active calls.
Repeated textual gun_names identifiers on one line are counted as one use-site.

The list begins Deadly,Rusty,Old,New,Shiny and ends Slow,Veteran,Agile,Bitcoin,
Online. Complete strings and source spans are in report.json and byte-preserved
member caches. All83entries are unique, including casefold comparison. Sorting
them case-insensitively gives a nonidentity83permutation, recorded as a SOURCE
DESCRIPTOR. No target statistic selected that ordering and no ciphertext key
mapping was fitted or claimed. A cipher interpreting raw values as word indices
and alphabetic ranks would be a new local hypothesis requiring its own frozen
prediction/recovery/control experiment. Count83alone supplies no such evidence.
Generic names such as Mystery/Secret are not independently identified Eyes links.

Bounded inspection:60eligible Lua paths match the frozen prefix; first32in
archive-index order were read,396249bytes.28eligible paths remain uninspected.
The claimed fourth copy is neither confirmed nor refuted; we did not widen
the budget to find it. This is not a census of every game83entrytable or every
possible clue. Three duplicate copies are one source chain, not independent
confirmations. No external source/history/chronology requests were made.

Archive: D:/SteamLibrary/steamapps/common/Noita/data/data.wak,42467033bytes,
SHA256c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3.
It matches N114's pinned installed archive/index. That provenance is unsigned
local installation metadata, NOT pristine depot or original-build/authorship
authentication. N114small validated parser is an explicit hash-bound dependency;
no old-workspace framework or external/game code was executed.

Independent check.py imports no producer/parser. It sequentially reparses all
14745archive index records, verifies all32selected raw bodies and3saved member
hashes/offsets, separately tokenizes the literal quoted lists, reproduces counts,
ordered equality and casefold ranks by pairwise comparisons, checks every saved
textual reference/line/span, and rejects3damaged order/span/permutation records.
The source-list parser admits literal strings/commas/comments only and does
not interpret arbitrary Lua expressions. The independent strict list verifier
finds only unescaped literal strings in these actual lists. Neither constitutes
full Lua program evaluation or a proof about indirect uses/mutations.
Audit PASS_INSTALLED_BOUNDED_83ENTRY_WAND_LIST_SOURCE.

Exact member offsets/sizes/source/list/code/protocol/old-index/archive/corpus
bindings are in report.json and audit.json. Commands: uv run --no-project
python -X utf8 -B experiments/wand_name_table/run.py and check.py.
No key/language fits, target scoring, anagrams/acrostics, hash seeds or generated
plaintext. The sole full corpus remains1036cells, unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Cipher coordinates zero-based/header-inclusive/half-open; source lines one-based,
byte/archive spans separately named. All actual data previously exposed.

This supplies reproducible candidate ordering material for a later explicitly
defined test; it does not establish that sorting/indexing this list is intended.
No historical mechanism, key, language, meaningful plaintext or solution found.
