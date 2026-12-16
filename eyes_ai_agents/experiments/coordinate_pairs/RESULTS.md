# Quinary coordinate pairs: no coherent English lead in two fixed readings

Two trigrams were unpacked into their three base5digits and treated as three
5x5 row/column coordinates, then decoded with one unknown25-letter English
square (j merged into i). This differs from N217word units, N218two-character
units, and N06one-raw-trigram/one-character homophony. No inherited key or
plaintext was supplied. The two layouts were frozen before fitting:

- raw: all1036 values, canonical panel concatenation, paired from position0;
  yields1554 coordinate letters.
- zero_delimited: N222's FIRST parity-compatible order, E3/W3 swapped; remove
  allsix000markers and pair from after each; all1030remaining values retained;
  yields1545 letters. The order was SELECTED on prior evenness, not independently
  evidenced or language-selected. Its even lengths are not evidence of meaning.

Both planted tests recovered100percent of reserved letters (518+515=1033) using
keys selected ONLY on training. Their texts came from fixed disjoint last20percent
resource windows; the quadgram resource uses its first70percent. Synthetic
trigrams can use0..124, explicitly distinct from the actual0..82 analysis corpus;
no synthetic input was substituted for any target panel.

All six fits completed their fixed8x200000proposals; all48final restart keys and
scores are retained. No timeout, retry, phase/period change or source edit.
Two actual and two matched global-relabel controls then decoded as follows:

| Arrangement | Actual reserved mean log10quadgram score | Control | Whole output |
|---|---:|---:|---|
| raw | -6.280123 | -6.275263 | Incoherent |
| zero_delimited | -6.251694 | -6.296928 | Incoherent |

Both actual full outputs and both full controls were inspected, not just selected
fragments. The small zero-layout score advantage does not make its output
readable. One control per layout is not a calibrated statistical test. Planted
coherent-text reserved scores were-4.140757/-4.229746, for reference only, not an
independently justified significance threshold or language classifier.

This is NO PLAINTEXT LEAD under the exact two coordinate/English-square models,
not a proof excluding coordinate ciphers, English, another language, other
periods or a different reading convention. The optimizer is heuristic. A
successful planted recovery verifies these tests' capability on those examples,
not global optimality or a guarantee on arbitrary texts. No new variants follow.

## Scope and validation

Fitter receives only firstfloor(2N/3) decoded letters. The key is frozen before
the remainder is decoded/scored; actual data and resource were all exposed in
earlier investigation, so this is retrospective evaluation. Derived source-pair
coordinates refer to canonical fullpanel zero-based positions; decoded-letter
positions are a separate coordinate system. The raw layout retains EVERY one of
1036source cells; delimiter layout explicitly removes only the six markers.

Independent audit reconstructs source-pair ordering and all coordinate labels
using string base5digits, strips/normalizes the raw language resource separately,
scores all48selected restart keys using tuple quadgrams instead of the binary
lookup index, checks best-training-only selection, frozen full outputs and both
perfect planted suffixes. It verifies code/input/resource/model/runtime/corpus
hashes and terminal exit0 statuses for every fit. This does not replay every
proposal or prove global optimization. Source/control permutations, source-pair
origins and private synthetic keys are recorded in inputs.json; freeze.json pins
all code before fitting. audit.json binds summary.json and the independent checker.

The experiment reads only the pinned resource bytes from N06, importing no old
solver or framework. No game, settings, external messages or source execution.
Core verify.py remains a baseline check, not a cipher-solution certificate.
The Eyes remain unsolved: no established mechanism, key, language or plaintext.
