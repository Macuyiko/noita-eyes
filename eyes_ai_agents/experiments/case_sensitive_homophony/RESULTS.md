# Case-sensitive direct homophony with digits: calibrated, no plaintext lead

**Both larger-alphabet profiles pass planted recovery; neither produces a
coherent nine-panel target plaintext.** This revisits N06's lowercase models
with a genuinely different character model, not an assumed26-letter cap.
It is a heuristic no-lead result, not exclusion of static homophony, English,
Finnish, metadata or other character alphabets.

The only decoder is a shared static rawsymbol->character map, with homophones
allowed. No shuffle, state, isomorph plaintext identity, crib or carrier pool
constraint is fitted. First rawcells are explicitly hypothesized external
metadata and unused: full1036retained,1027bodycells modeled. Profileen63has
uppercase26/lowercase26/digits10/space; fi69has uppercase29/lowercase29/
digits10/space. Case is preserved, NFCnormalized; otherchars become collapsed
spaces. These profiles are scoring hypotheses, not recovered alphabet sizes.

| Profile | Plant0 reserve | Plant1 reserve | Actual result |
|---|---:|---:|---|
| en63 | 341/348 (97.99%) | 337/348 (96.84%) | Incoherent |
| fi69 | 341/348 (97.99%) | 344/348 (98.85%) | Incoherent |

All four plants exceed the frozen90percent gate before corresponding target
and control fits. Every complete target output was inspected; isolated words
or shared readable-looking fragments are not treated as decipherment.

| Profile | Target prefix | Control prefix | Target reserve | Control reserve |
|---|---:|---:|---:|---:|
| en63 | -2086.50625 | -2063.97889 | -1722.29754 | -1872.40487 |
| fi69 | -1858.05906 | -1845.60017 | -1580.05783 | -1518.29440 |

The one matched control is not a statistical null distribution or p-value.
English's reserve-score advantage alone is no plaintext evidence, especially
with an inferior prefix score and incoherent full outputs. No parameter was
selected by the reserve/control comparison or repaired afterward.

Four fresh unknown mapping/carrier fixtures use two fixed reserved-source
offsets per profile, all nine raw panel lengths, arbitrary unused firstcells.
83carrier slots are frequency-allocated to present plaintext characters,
with two slots where required for adjacent identical characters. Cipherbody
carriers exclude the immediately previous rawsymbol, without source/pool/
coverage resampling. They are fresh cryptographic keys, not blind tests on
unknown literary sources. Fixed original N06sources train models on their
first70percent; plants come from the last20percent at offsets23000/26000.

The small current N06annealing kernel and N282static fit wrapper are unchanged
and hash-bound. All8fits complete eight250000proposal starts:16million
proposals/64restart scores, no timeout/extra seeds. Highest679prefix objective
selects each fixed map; raw[1:floor2n/3) trains, raw[cut:n)348reserve scores,
with no ngrams crossing split or panel. All target data were exposed before
the test, so this is retrospective validation, not a blind historical holdout.

Independent check.py reconstructs case-preserving normalization and scalar
Counterquadgram/monogram scores, checks every selected fixed map/text/accuracy,
all supplied plant mapping/source-slice/input/key hashes and proper raw split.
It verifies control BODYsplit counts/bigrams/endpoints and global repeated
4gram counters, retaining known copied contexts rather than shuffling them
away. Model-table construction is shared, explicitly hash-bound; nonselected
restart maps were not stored or independently audited. No global optimizer
or unique historical key claim is made. No old workspace is imported.

Positions raw0basedheaderinclusivehalfopen; no firstcell meaning is established.
No plaintext, mechanism or language is recovered. Other punctuation/case/
metadata/cipher policies remain outside this exact test; no automatic
alphabet or objective expansion follows the no-lead result.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
4798242e0503ff453ca8baf1847f55f44044848e50bbab729b6559f5a9dfaae6.
All source/model/dependency/input/key/plan/code hashes and selected texts are
in result.json; checker/result hashes are in check_receipt.json.
