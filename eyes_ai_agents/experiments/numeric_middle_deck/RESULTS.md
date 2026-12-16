# Literal middle-insertion deck: no plaintext lead

One concrete decoder was attempted: numeric initial deck0..82, select the
observed card, record its rank, remove it and reinsert at index41 of the
remaining82cards. An unknown fixed rank-to-character map may have homophones.
Reset once per panel. This tests the unique middle position, not arbitrary
initial deck/order/center, and adds no passage or word-equality hypotheses.
No creator evidence establishes this algorithm.

Two explicit framing hypotheses and two language profiles were frozen:
h0models all1036rawcells, h1ignores raw0 then models1027cells; English37
(lowercase26,digits10,space), Finnish40 (lowercase29,digits10,space). These
profiles are scoring assumptions, not established alphabet-size limits.
Other cases, punctuation/uppercase alphabets and languages are not excluded.

## Recovery and actual results

| Profile/framing | Plant1 suffix accuracy | Plant2 suffix accuracy | Actual fit |
|---|---:|---:|---|
| en37 h0 | 100% | 0.29% | UNRUN: failed recovery |
| en37 h1 | 1.72% | 98.28% | UNRUN: failed recovery |
| fi40 h0 | 99.71% | 100% | Incoherent |
| fi40 h1 | 99.71% | 100% | Incoherent |

The gates were both plants >=90percent before actual/control fitting. No
English target output was fitted or judged; its recovery failure is a method
limitation. Both Finnish frozen outputs have Finnish-looking local fragments
but no coherent nine-panel plaintext; all full outputs are saved, without
selecting readable excerpts. No initial order, character map or text is
identified as historical. Failed heuristic text recovery is UNKNOWN, never
a mechanism or language exclusion.

| Admitted case | Target suffix score/character | Control suffix score/character |
|---|---:|---:|
| fi40 h0 | -4.16956 | -4.49256 |
| fi40 h1 | -4.23779 | -4.43900 |

The target beats one control on this objective but remains incoherent. One
control supplies no significance distribution or validated plaintext claim.
It preserves raw split panel histograms/bigrams, segment endpoints and exact
global repeated4gram counter. The middle-deck transform does not necessarily
preserve corresponding transformed statistics, so this is a contextual
comparison, not perfect equality of all nuisance effects.

## Scope and verification

All eight plants retain full raw-nine shapes, using two frozen reserved-source
offsets with no resampling. Rank41excluded from carriers so selected cards
never repeat immediately; homophone pools allocate the other82ranks across
present source characters by frequency. These are fresh unknown map recovery
tests with a supplied literal deck, not arbitrary-deck key recovery.

Each completed fit uses eight original250000proposal N06anneals, selected by
training score only. Raw[ h:floor(2n/3) ] selects the mapping, raw suffix348
scores it with the same map, carrying deck state through the split. There are
12completed fits (8plants,4admitted actual/control),24million proposals; no
extra restarts or alternative centers were added. All target data exposed;
the split is retrospective, not a blind historical holdout.

The same small current N06annealing kernel and language objective are reused
and hash-bound; no old workspace or large solver framework is imported.
Digit-preserving lowercase NFC normalization is new and hash-bound, using
the original pinned Gutenberg1661and10481sources and first70percent model
training. No in-game source correspondence or Finnish language is assumed.

Independent check.py derives all decoded ranks with an inverse position
array rather than pop/insert, replays every supplied plant map, checks all
selected frozen output texts/accuracies and scalar quadgram+Counter monogram
scores, independently checks the normalization and control invariants, and
checks input/key/dependency hashes. Model-table construction is shared, not
independently reimplemented. Nonselected restart maps were not stored or
independently audited; their scores alone are diagnostic.

Positions are raw zero-based, header-inclusive, half-open; sole analysis
input is all1036cells of data/corpus.json. NumPy2.3.5/Numba0.62.1.
Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
e92d25935acb9b3f020eb07446c2ed57dad698ef67edc0c8fabd9f141af2b5fc.
Plan/code/resource/model/control/key/input hashes are in result.json;
checker/result hashes are in check_receipt.json.

Stop this literal middle-center attempt; no automatic nearby-center,
language-map seed, header or deck-key expansion follows its failure.

Budget correction: the original report and N282ledger overcounted12fits as16.
The eight plants plus four actual/control fits total12, each with2million
proposals. RESULTS.initial.md preserves the original report; result.json,
all runs, scores, maps, gates and outcomes are unchanged.
