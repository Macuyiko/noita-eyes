# Cursor-reading triage, before any letter fitting

Hypothesis: eye directions are commands and centre/0 selects the current cell.
Use canonical trigram digit order, not physical row order: 1up(y-1),2right,
3down,4left. Start each panel at(0,0). Explicitly hypothesize full[0] external
to the command stream and use full[1:n]; load/hash all1036 actual cells.
This first-symbol role, command meaning and reading order are NOT established.

One deterministic triage pass, no key or language optimization: compare continuous
cursor versus reset-to-origin AFTER every selection. For each, report exact
unbounded selected coordinates and their projected mod5 cell IDs. Projection
is a possible toroidal5x5keyboard, NOT an evidenced grid or additional period
search. No clamping, orientation/key/phase sweep, space assignments, suppressed
outputs, coalesced zeroes, padding or special000 exceptions.

Report selection counts, class alphabet sizes, most frequent selected cell and
longest identical-cell run, with exact original trigram/digit indices. Every
centre eye emits exactly one selection, including repeated centres. All move
commands are processed; final moves need not emit text. No discarded source
cells besides the explicitly converted first-trigram hypothesis. A possible
objection is forced repeated letters from zero runs or excessive coordinate
alphabet size. These are conditional observations, NOT a language exclusion.

Budget four summaries (2cursor semantics x unbounded/mod5), all3081body glyphs.
Control/sanity: translating origin preserves within-panel coordinate equality;
right/select/up/select has two distinct cells; consecutive selects repeat a cell
without reset. Record raw corpus/code/plan hashes and source positions. No heldout
prediction, language evidence or statistical claim; all target data exposed.
Extend effort only if the literal profiles earn a concrete reason to fit letters;
do not invent space/zero exceptions to rescue a failed interpretation.
