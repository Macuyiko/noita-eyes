# N352: frozen whole-word source test

Model: a static function from each ciphertext label 0..82 to one normalized
word. Different labels may share a word. No state, injectivity, word alphabet
cap, crib, per-panel dictionary, or word deletion. Test both H0 (all raw cells)
and H1 (raw cell 0 external) independently, with one shared map across panels.
Each panel corresponds to a contiguous word passage in ONE selected collection;
starts may overlap/reuse. English PG2591, Finnish PG45046 and German PG77905
are the complete frozen source list, tested separately. Lumikki is only a
thematic motivation, not an established source or language. Earlier N217/N294
tested short game fields, not these longer word passages.

Inputs: sole full data/corpus.json (1036 cells), existing N242 full control,
and cached raw_2591.txt, raw_collection.txt and de.txt. Record exact hashes.
Decode UTF-8-sig, select between the first Gutenberg START and END marker lines,
NFC then lowercase, tokenize with Unicode Python regex \w+. Include all body
frontmatter/tale boundaries. No variants or source additions after results.

Fit raw [H:floor(2*n/3)) only (688 or 679 cells); reserve the remaining 348
cells. All target ciphertext/source materials were previously available and
partly inspected: retrospective evaluation, not blind discovery. A source start
must have enough words for the entire panel. Repeated CT labels must match
identical source words in the fit prefix. Store first failing repeat-pair ID
for EVERY start; zero denotes a survivor. If any panel has no survivors, this
source/framing cannot jointly fit. Otherwise join nine domains with a common
map, sorted by domain size, ascending starts, first consistent assignment only.
Freeze it before computing reserve scores. Unmapped labels predict UNKNOWN.

Budget: scan every eligible start of these three cached collections, both
framings, actual and N242 control. Joint search capped at 100000 nodes or
60 seconds per case; cap means UNKNOWN, never exclusion. No optimizer/retries.
Controls get identical selection budget. N242 preserves counts, bigrams and
repeated-fourgram multiplicities, not all longer structure; one control is not
a null distribution or significance test. Overlapping starts are not replicates.

Recovery before actual: fresh synthetic full-nine-shape sources, distinct
83-word maps, seeds 352001/352002 for H0/H1; recover known offsets and common
map from prefix and predict all suffix words. Also verify a repeat-conflict
negative and tiny exhaustive scans. These establish executable search coverage,
not natural-language recovery or correctness of the historical mechanism.

Independent check: normalize/tokenize using a character scanner, reconstruct
repeat constraints by grouping positions, check every stored rejection and
every survivor directly, verify all scan coverage and synthetic offsets/keys.
Run baseline verify.py and append a scoped ledger record. An empty domain
excludes only this fixed static-word/source/tokenization/framing conjunction.
