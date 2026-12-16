# All two-attachment trees on full W3

Keep N974's 83 slots, 41 inputs, and two private
head-tail slots per input. Exactly two inputs attach
away from the spare slot. The directed attachment
edges either form a chain, share a parent, or are
disjoint. Up to renaming this gives four chain
orientations, three shared-parent orientations, and
three disjoint orientations. In a chain the two
head/tail choices are ordered.

Adapt N975's next-use routing. Use one distinguished
input for each child or parent, and represent all
other inputs by unnamed increasing chains. Track
first emission of the spare and every distinguished
slot. At observed distance-two returns, constrain
the three input types to either attachment's return
word. At other positions forbid those words.

Freeze the full W3 raw-3 body, retaining all its
cells and all three return locations. For each shape
construct one W3-sized source with both kinds of
return planted on those locations. Use seeds
976000 plus the case index. Resample only if there
is an unintended extra distance-two return, at most
eight attempts. First verify the known word; then
recover with no input or initial deck pins. Use
16 CP-SAT workers and 20 seconds per blind control
or eligible target. A replayable blind control opens
its corresponding Eyes run. Report infeasible
statuses as provisional pending independent proof.

Any complete model must reconstruct the full input
word and distinct starting deck and replay all
selected cells. The actual corpus is already exposed,
all 1,036 cells are loaded, and raw coordinates are
zero-based, header-inclusive, half-open. No common
reset, plaintext ties or language assumption in this
first full-panel test.
