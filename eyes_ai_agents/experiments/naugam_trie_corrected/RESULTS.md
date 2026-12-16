# N666: corrected folded swap-and-rotate source still not recovered

**UNKNOWN, no fitted key and no target fit.** The corrected source recovery
run returned UNKNOWN after716.514 total/711.439 native seconds against a600
nominal-second budget. It used16 workers, seed665, first solution, no hints:
1,301,392 branches and318,576 conflicts. The original process was awaited
through its shutdown overrun, not restarted. Memory peaked around42GB in
observations and then fell during return/cleanup. This is no exclusion of
the swap-and-rotate family and supplies no plaintext or key.

## Why this is separate from N665

N665's physically valid source used only40 output labels and14 heads because
random head draws were merely solver hints. That calibration was deliberately
interrupted and preserved, not called UNKNOWN or retrospectively repaired.
This prospectively registered experiment uses a fresh fixed seed666000 and
direct head assignments, leaving N665's source/code/abort intact.

The full retained target-prefix tree and three input-word hypotheses define
equivalence classes of source head choices. Sibling classes must have different
heads. Draw one head0..40 per class in ascending order; when it conflicts with
an already colored neighbor, choose its first cyclic successor not excluded.
The graph's maximum degree is2, below41, so generation is guaranteed. All draws
and chosen values are saved and independently reproduced. No optimizer, hints,
resampling, coverage repair, seed search or recovery outcome selects the source.

The corrected source has all83 eye labels and all41 heads in training; all83
appear overall. It passes the preregistered coverage condition, and a literal
known key generates every observation and equal input word. Generator family
and full topology, including reserve, were already exposed; this is not an
untouched historical holdout. The key/message itself is newly generated.

## Frozen physical model and evaluation

Parameters remain83 cards,D33,S8,K41. Input h in0..40 emits deck[h], swaps h
with(h+33) mod83 and rotates right8. One arbitrary COMMON initial deck is the
unknown key. The fixed read window ensures automatic no adjacent repeated
outputs: the emitted card moves by41 to a slot outside0..40. This is a
mechanism hypothesis, not an established explanation of the Eyes.

Raw0 is external. All1036 corpus cells are loaded; raw1 onward gives1027
retained cells, with retained t=raw t-1 explicitly. Train E1,W1,E2,E4,W4,E5
has667 retained cells, reserve W2,E3,W3 has360. The only input-word hypotheses
are offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). Positions in those names are
raw zero-based/header-inclusive/half-open. No Caboose/stutter, language,
numeric key-order or initial-deck recipe. These equalities are assumptions.

The exact encoder is frozen from N665: one state per shared ciphertext
prefix, coupled partner swaps, AllDifferent live-card occupancy at every state,
and safe per-card trie domain pruning. The native model has43,054 variables,
84,630 constraints,577 distinct training edges and21,113 live-card states.
After the per-card relaxation,1,708,211 slot candidates remain:81 of83 initial
cards retain all83 slots, one has41 and one74. That explains the weak initial
relaxation, not what the full native solver internally knew at termination.

The first fitted key would have been frozen, then a consistent training-only
bijective input-name map frozen, then all360 source reserve inputs forecast.
No fitted key was found, so alignment/decoding/predictions are null and the gate
is false. The actual Eyes training fit was not admitted. No full target key
or withheld source truth was supplied to recovery.

## Independent checks

Audit PASS for mechanics and records, not for recovery capability:

- Twelve tiny complete-key oracles,15,955 independently enumerated candidates,
 112 returned tiny physical cells, word/domain and source checks.
- Fresh deck, equivalence classes, sibling graph, random draws and cyclic
  conflict resolution regenerated using graph traversal rather than union-find.
- All1027 source outputs/inputs, prefix topology, copied words, no adjacent
  doubles, key/input/source hashes and coverage independently checked.
- Separate explicit transition-relation arc consistency gives exactly the
  native preprocessing domains, with a literal known source-key position
  retained at every modeled live-card state. Different pass order takes13
  passes versus producer's2, but final domains match exactly by SHA256.
- A no-search diagnostic builds a complete planted assignment for the EXACT
  frozen native model. All43,054 variable domains and84,630 constraints pass:
  566 active AllDifferent,577 tables,41,913 active linear and41,574 inactive
  conditional constraints. Its model hash matches the blind run. Source truth
  is used only in this separate diagnostic, never supplied as fitting hints.
- Frozen-key/alignment gate logic, absent target fit, status and artifacts checked.

The complete known assignment proves encoded source feasibility without
recovering it by search. UNKNOWN therefore remains a computational capability
failure, not an infeasibility deduction. The source correction also does not
turn N665 into a successful run. No timing speedup is claimed across different
source fixtures/model sizes.

## Next useful distinction

An unchanged seed/runtime retry is not justified. A concrete stronger encoding
is available: equal input words keep a constant relative card-label mapping
throughout the word. The observed partial map can therefore tie corresponding
card positions at aligned intermediate states, beyond the emitted-head ties
currently supplied. Such redundant transport constraints need a separately
frozen derivation/control test before another recovery attempt. They were not
added during this run and are not claimed to have recovered anything here.

All actual data were historically exposed; target prediction would be
retrospective. The cipher remains unsolved and this family remains open.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_trie_corrected/run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_trie_corrected/assignment_check.py
uv.exe run --no-project python -B experiments/naugam_trie_corrected/audit.py
```

Receipt SHA256:
c95cf62bafafb5e23be5daf1d7a9b19a85456d557b5df5a0ed7451ced8ca86e9.
Independent audit SHA256:
e884036ae35652ea3ae67e6419723fccc6b934c999a4f0947f7f0b6cdcbdd5c6.
Complete-assignment checker SHA256:
1f14783329cfb8f0655fbc3921a94771ecd0347c9cf69e8aacca255d2c265941.
Exact corpus, source/input/key, draws, encoder, plan/model, domain and frozen
alignment hashes are preserved in the JSON artifacts.
