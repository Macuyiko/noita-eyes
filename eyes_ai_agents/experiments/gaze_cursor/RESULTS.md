# Literal gaze-as-cursor reading has a key-independent repeat obstruction

No language optimizer or letter-key search was launched. All1036 actual symbols
were loaded; the explicit first-trigram-as-metadata hypothesis processes the
remaining3081base5glyphs. Every0 emits one selection. There are768 selections
across nine panels under either frozen policy.

The continuous unbounded cursor visits379 distinct selected cells jointly;
resetting to origin after selection visits62. Projecting coordinates onto a
toroidal5x5board gives25 classes in either case, but leaves a stronger objection:
E2 has six consecutive selections of one cell with continuous movement, and
five at the origin with reset-on-selection. Any FIXED cell-to-character key
therefore emits six/five identical characters, regardless of its alphabet/key.

The short source witness is especially concrete:

`0 0 4 2 0 0 0 0` = select,select,left,right,select,select,select,select.

It spans E2[76,digit2] through E2[79,digit0], inclusive, in the canonical
trigram base5digit traversal. Its explicitly converted flattened-glyph interval
is[230:238), NOT a trigram interval or physical-row coordinate. Left/right return
the continuous cursor to the same cell, so all six selects print that cell.
After-reset selection changes the first output, but the following five print
the origin. Exact source selection coordinates are recorded in audit.json.

This is a poor fit for ordinary letter-only typing. It is NOT a proof excluding
all text, command ciphers or keyboard sizes: those outputs could be whitespace,
punctuation, padding, or0could mean something else. No spaces were assigned,
outputs suppressed, zero runs coalesced, dynamic keyboard added or alternate
period/reading order fitted to rescue it. No claim that000 has no meaning.
The hypothesized first-cell role and centre-select rule remain unestablished.

Independent replay uses prefix sums and differences instead of step/reset
simulation, confirming all768selected coordinates under both policies and all
mod5labels. It checks source/code/plan hashes and the compact raw command witness.
Origin translation was checked as an equality-preserving mechanical control;
there is no random null, pvalue, unseen prediction or significance claim.
All target data were previously exposed. No key exists or is fitted here.

result.json preserves every selection's canonical[trigram,digit] source pair;
selection-output indices are a separate coordinate system. The sole analysis
corpus is unchanged. This bounded triage parks the literal reading without
building a decoder or extending it into a grid/space-rule search. Eyes unsolved.

Correction record: the initial compact example was incorrectly transcribed as
00130000 (up/down). The exact source is00420000 (left/right). The original
768-coordinate audit and six/five-run counts were correct, but adding the
incorrect literal assertion failed. A stale earlier PASS receipt was then
mistakenly accepted when registering N225. N225's source-string clause is wrong;
the append-only N226 correction supersedes it. The failing checker and stale
receipt are preserved as audit_with_incorrect_witness.py and
audit_before_witness_correction.json. The current audit freshly verifies the
correct string, its exact source coordinates, and all selected coordinates;
its code hash is checked against the current file before recording N226.
Passing baseline verify.py did not validate the erroneous experiment clause.
