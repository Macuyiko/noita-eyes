# N667: valid observable state transport, source recovery still UNKNOWN

**No recovered key and no target fit.** The fresh source run returned UNKNOWN
after661.055 total/656.585 native seconds against600 nominal,16 workers,
seed667, no hints, first solution:976,066 branches/182,207 conflicts. No
key was found, so the training-only input-name alignment and360-cell reserve
forecast were not reached. The actual Eyes fitting gate stayed closed.
This is a capability failure, not an exclusion or decryption claim.

## New deduction, unchanged physical assumptions

N666's folded83-card/D33/S8/K41 model remains fixed: emit at head h in0..40,
swap h with h+33, rotate right8, common arbitrary initial deck. Raw0 is external.
All1036 actual cells are loaded;1027 retained cells have retained t=raw t-1.
Train E1,W1,E2,E4,W4,E5 has667 cells; reserve W2,E3,W3 has360. The only
input hypotheses are offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). These are assumptions, not
plaintext facts. No Caboose/stutter, language or numerical-key recipe.

The added relation is a consequence, not an extra input equality. At the
start of a common input word, the two physical decks differ by one card-label
permutation. Identical position updates preserve it. The paired output labels
therefore fix an observed partial map whose mapped cards occupy equal physical
positions at every aligned frame throughout the word.

Only outputs at offsets1..L-1 define that map. Frames1..L begin AFTER the
untied entry input and include the state after the last common input. The
entry output is not used to extend the map. Only card states already live in
the exact prefix model are linked; there is no guessed map completion.

In the co-rotating variables, physical position is(a+t*S) mod83. A link means
aB=(aA+(tA-tB)*S) mod83. The implementation unions physical-position classes,
intersects their rotated domains and alternates this with safe trie transition
propagation. Native constraints supply spanning modular equalities and unary
domain cuts. The base physical chronology and all its constraints are unchanged.

## Actual effect on this source model

Fresh667000 uses direct random/greedy head assignment, the N666 corrected
generator algorithm with a separately fixed seed. Full output coverage is83;
training covers82 outputs and all41 heads. This passes the preregistered>=82
threshold: one unobserved label has a residual initial slot once all others
are identified. No seed replacement or coverage repair occurred.

The source preserves the full exposed target prefix topology and copied input
words. Reserve topology was used in generation, explicitly structural
conditioning rather than an untouched historical holdout. No source key enters
fitting hints or constraint selection. The key/message itself is newly generated.

| Source preprocessing quantity | Before | After transport |
|---|---:|---:|
|Live card-state variables|20,382|20,382|
|Candidate slots|1,647,298|1,646,975|
|Total initial-domain slots over82 observed labels|6,755|6,755|
|Initial singleton domains|0|0|

There are1,476 frame relations, all retained as spanning links, giving18,906
physical-position classes and28 unary cuts. Domain pruning removes323 slot
candidates but does not shrink the initial domains. This is a profile of a
necessary relaxation, not a count of physical keys or identified key bits.
The modular equalities can still strengthen joint native reasoning, but this
run did not recover a key within its budget.

The native model has43,062 variables and83,190 constraints,577 training tree
edges. It was awaited through its return overrun; no restart or source/key
selection was performed. N666's different seed/source/encoding means the
661-versus716-second outcomes do not establish a speedup.

## Verification

Before the large fit,12 tiny cases over5/7 cards enumerate ALL30,960 initial
keys. Every one of the15 base-valid keys satisfies the transported frame
relations and survives pruning. Thus no valid key is removed in those complete
oracles. Eight copied-word positives include untied entry inputs; four
forced-double negatives verify the unchanged no-double mechanics. Native
feasibility agrees with the complete key oracles.

The independent audit imports no producer. It regenerates the fresh key,
word/prefix classes, random head draws and greedy choices by graph traversal,
checks the full source's physical inputs/outputs, maps and topology, and derives
frame endpoints directly. Its explicit per-edge transition relations plus
pairwise modular links recompute EXACTLY the pruned domains by SHA256, despite
a different pass order (13 passes versus producer's2). Every literal known-
source position remains valid and all1,476 physical-position relations hold.
Returned tiny keys also receive forward/inverse/ciphertext-decoding replay.
Freeze/alignment/admission hashes and absent target fit are checked. PASS.

These checks validate the deduction and encoding mechanics on controls, not
unknown-key recovery or historical authorship. All target data were previously
exposed; no meaningful plaintext, language, predictive target result or family
exclusion is claimed. The source predictive gate failed before any forecast.

## Boundary

Both shared-prefix occupancy and observable word-state transport now have
calibrated negative recovery results for this parameter example. An unchanged
seed/budget retry is not supported. Further work needs a substantially different
representation or a separately justified necessary-condition analysis, rather
than treating more solver time as evidence for or against the cipher family.
The earlier two-pile front-insertion exclusion remains independent and unchanged.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_word_transport/run.py
uv.exe run --no-project python -B experiments/naugam_word_transport/audit.py
```

Receipt SHA256:
bed427bd0483292a4d91ef6016dd2c98e3583f4921243ba9791dbeae57889b4f.
Independent audit SHA256:
9f4c7160fefaf99f2524554fd1d72585ac09f1ee7348f6540b4879d6047048c8.
Exact corpus, source/input/key, encoder, plan/code, domain/model and frozen
alignment hashes are preserved in the JSON artifacts.
