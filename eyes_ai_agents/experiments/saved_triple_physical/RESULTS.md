# The saved three-word geometry is not a complete physical key

The exact saved N730 actual delete1 layout fails under **every one of its
4320 compatible initial head orders**. Of those orders,96 fail on E1[0]
and4224 first fail on E1[49]. No order reaches a complete legal decode,
even before testing the retained input-word hypotheses. This rejects the
saved COMPLETED layout, not its whole geometry family or the chosen word
policy.

The model and chart are unchanged. It is the N718 nine-card stable-extraction
moving-blank rule with80 allowed input triples. Initial blank is012; the
front3 cards may be in any of6 orders and the remaining6 in any of720.
All first symbols are ordinary emissions. No language or input alphabet
cap37 is imposed. No new chart was fitted or selected.

## What was tested

The frozen layout is
`experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json`.
Its geometric map equations for E2repeat, E4/W4 and stutter are independently
recomputed and pass; E4/E5 is deliberately absent. These are equal-input
hypotheses, not established plaintext. Physical replay tests the missing
condition: whether the head histories can actually execute those outputs
using the allowed input triples on the evolving tile/blank board.

|Fixed layout|Initial orders assessed|Full legal orders|Orders also honoring3word hypotheses|
|---|---:|---:|---:|
|Actual saved chart|4320|0|0|
|Known source718000, card-renamed|4320|1860|1860|
|Known source718001, card-renamed|4320|2410|2410|

The source layouts are given, with initial card frame hidden by a frozen
global renaming preserving blank012. This validates frame enumeration and
physical replay, NOT unknown-layout recovery. Each known true frame is
retained. All orders are assessed, not stopped after a good source result.
The many legal source orders are compatible alternatives, not independent
replications or recovered historical keys. Actual results do not use the
source keys or inputs. Each layout completed in under1.1s, below60s.

## Why this does not reject the active partial layout

The three geometric maps do not mention15 initial-slot tokens:

    5,10,13,29,36,39,47,49,51,53,56,59,60,72,74

Their15 addresses can be reordered in15! =1307674368000 ways without
changing those necessary geometric map equations. We tested the ONE saved
assignment of those addresses. E1[0] already uses a free token. None of
the4320 failure certificates precedes free-token use, so the stronger
filler-independent rejection criterion fails. Completion search remains
open; no family, alphabet or passage-identity exclusion follows.

This makes the earlier warning about arbitrary filler completion concrete.
Producing a SAT geometric layout does not justify calling its unconstrained
addresses a physical key. Conversely, failure of that completion does not
invalidate the observed isomorphs or prove the dropped E4/E5 passage false.

## Independent replay and an exact state simplification

The producer follows initial-slot token histories and stable-extracts card
lists. The separate checker instead moves literal tiles on an84-position
board. It reconstructs a head by ordering cards on their binary target-
membership histories, most recent event having the highest priority;
ties use the initial head order. This is exactly stable extraction.

Once all9 membership histories differ, subsequent head order is independent
of the initial frame. For the saved actual E1 trace this happens before
position5. Thus all orders surviving the opening converge long before
the common failure at49. The audit caches only that mathematically identical
suffix, checks every frame's first error and separately reconstructs all
positive word inputs. Other formal panel traces coalesce by positions5..9;
those are hypothetical head traces where legality has not been established.
This does not by itself supply an unknown-layout recovery method.

Literal full forward and backward board replay verifies4144 positive
key/cell cases (known true and first saved compatible frames for both
sources), returning the initial head and board exactly. All12960 initial
frame results, raw inputs, control bindings and input/code/layout/plan
hashes pass the independent audit.

The first checker run exposed a temporal weighting bug in its history
representation: it gave old selections higher priority. Changing the newest
selection to the next higher bit corrected that independent implementation;
the producer/layout/model were unchanged, and the entire audit was rerun.
The passing checker hash and exact result hash are in audit.json.

All1036 actual cells from data/corpus.json retained, no substituted fixture.
All source and target data previously exposed. No holdout prediction,
language fit, plaintext recovery or significance claim. Positions zero-based,
header-inclusive; intervals half-open. No native solver or old-workspace
dependency.
