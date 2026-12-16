# N60 — original public machine reproduced; only constant seeds under three hypotheses

**No plaintext lead.** The original25cell public proposal reproduces all nine
published output strings exactly, including its previously reported gibberish.
No parameter, seed, schedule, digit order or header policy was fitted.

A new exact CONDITIONALboundary holds: if the THREEregistered alignments really
are identical plaintext under this fixed machine, every shared initial seed
must be CONSTANT. This includes arbitrary homophonic seeds over any alphabet.
Constant seeds remain compatible; this is NOTUNSATand is NOTan unconditional
Noita/automaton exclusion. The alignments are unproved plaintext hypotheses.

## Original source and fixed replay

N59acquired the original Lua at requested short commit prefix2eee005:
`automaton/init.lua`and `machine.lua`in `https://git.ignore.pl/noita-eyes`.
The exact source is a public authored proposal, not authenticated Noita code.
Original eyes/reading modules were not acquired or executed. All inputs here
come from the unchanged FULLcanonical1036cell `data/corpus.json`.

Each canonical value xis read as(x//25,(x//5)%5,x%5). Directions0..4select the
five exact25cell source permutations. Apply three actions in order, reset each
panel to `abcdefghijklm opqrstuvxyz`, then emit zero-based cell18when t%3==1,
cell2otherwise. First/header symbols are ordinary and included.

All nine strings match the public A01report, not just snippets or a selected
panel. For example E1starts`rutiezfv frk dlj jeoyzlohlxz`and W1starts
`ftuilzksckfocmegcglbqzebak`. Complete strings and every emitted original-cell
index remain in `results/public_automaton.json`. They have no independently
supported plaintext meaning. The reported public negative was known before
this test; exact agreement is retrospective replication, not a fresh prediction.

## All-seed reduction and exact scope

All actions only permute cells. Starting with identity labels0..24gives trace
I_m[t], the original cell emitted. For ANYshared seed function S,

```text
decoded_m[t] = S(I_m[t]).
```

Changing an injective seed only renames symbols; it cannot change any equality
pattern. For a noninjective/homophonic seed, an assumed equal-plaintext pair
imposes S(a)=S(b)on its two emitted original cells. The graph's connected
components are EXACTnecessary and sufficient equality constraints on S: a seed
is compatible iff it is constant separately on each component. No native solver,
key search or language model is required.

The tested hypotheses are EXACTLY:

-E2[39:71)=E2[74:106)
-E4[57:90)=E5[58:91)
-E4[68:102)=W4[71:105).

They assert IDENTICALdecoded characters, stronger than merely similar repetition
patterns. Their truth is not inferred from ciphertext isomorphs. Failure of the
model/hypothesis conjunction does not establish which assumption is wrong.

| Scope | Assumed pairs | Seed equality components | Forest edges |
|---|---:|---:|---:|
|Both positions in688prefix cells|31|6|19|
|All three full alignments|99|1|24|

The six training component sizes are19,2,1,1,1,1. Of68evaluation pairs,36are
already entailed by training and are NOTindependent predictions. Five further
independent equality edges suffice to join the six components:

| Pair ID | Ciphertext coordinates | Original-cell equality |
|---:|---|---|
|12|E2[51]=E2[86]|3=8|
|15|E2[54]=E2[89]|4=16|
|20|E2[59]=E2[94]|23=1|
|22|E2[61]=E2[96]|19=6|
|30|E2[69]=E2[104]|16=8|

The complete24edge source-grounded spanning forest is indexed into the99pairs
in the result. Independent BFSverifies every source pair, edge, acyclicity and
spanning component. All25cells then lie in one component, forcing constant S
for ANYalphabet. An injective seed is incompatible already on training. A
constant seed explicitly satisfies every equality and is retained as compatible.

The actual unique-character source seed agrees on0/32,1/33and1/34corresponding
decoded letters. These are diagnostics for the assumed identities, not language
accuracy measurements or proof that the aligned plaintexts really match.

## Controls and finite recovery checks

All16unchanged N44count/context/equality-preserving raw controls also have ONE
full seed component. Their training counts range1..7. Therefore the collapse
is NOTa positive discriminating Noita signal or evidence for this construction.
Every actual/control stream gets the same fixed semantics, same hypotheses,
same prefix/full split and zero fitting budget.

Controls reuse the explicitly verified N44generator and are checked against
N58's saved full control-metadata hashes, named panel/split histograms, all534
pinned values and no doubles. The producer imports this fixed control helper
from the checker; it is NOTa second independently invented control sampler.
The independent inverse-position/BFSimplementation still recomputes every
control output cell and graph/certificate.

-9375exhaustive mechanics:125SYNTHETICtrigrams x3slot phases x25initial markers,
  compared between original one-based assignments and geometric/inverse positions.
-All5actions checked; right/left inverse, down order2, pivot order4, up order6.
-64tiny equality graphs,1548exhaustive binary assignments: literal edge
  satisfaction iff the BFS/DSUcomponents are constant.
-32fresh full-size plants: each uses a supplied five-color25cell seed and20
  TRUEsupplied prefix equality constraints. Exact seed partition recovered
  modulo color renaming in all32;11136/11136frozen suffix color outputs agree.
  No coverage failures/replacements. These are conditional partition recoveries
  with GIVENequalities, not ciphertext-only key or letter recovery.
-16internal25cell conjugations transport actions, seed and read slots; all
  outputs remain unchanged. Raw glyph relabeling is NOTan invariance here.
-Seven negatives reject source hash error, reversed digits, shifted read phase,
  omitted headers, invalid forest, hypotheses-as-observations and constant
  compatibility falsely called UNSAT.

The separate same-agent checker imports no new producer/acquired code. It uses
explicit9|7|9geometry, inverse card-position motion, literal published-output
parsing and BFSinstead of producer DSU. It checks ALL1036canonical,16576control,
33152plant and16576conjugation stream cells, all source forests, regenerations,
seed/input/source hashes and exact finite counters. This is not independent
human review or construction authentication.

## Preserved execution failure

The first producer exited1on Windows' cp1252default while reading the acquired
UTF-8A01body. Mechanical/tiny checks and canonical traces/graph had been
computed in memory, but no result/controls/plants/comparison existed yet.
`FAILURES.md`records the diagnostic and stage. Explicit UTF-8decoding in BOTH
local readers resolves the I/Oerror; actions, data, seed, phase, hypotheses,
controls and budgets are unchanged. No failed cipher output was edited away.
The original trace summary is retained, not claimed as byte-complete stderr.

## Binding and reproduction

- Canonical corpus SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Original Lua actions A05:
  `f90356b5898a51aa9cdfb4d100e09bc4fb596066e7fdd02e45642c950bcc9e6b`.
- Original Lua driver A06:
  `a162f9da6fe0e45852dab9e35a7d73d375f1d6ec2b790160f98e6616ca86496f`.
- Five action permutations:
  `4d6fd2033906da4f3c3f5405d2bf70501f7fc025ee52a90b550105fac170b602`.
- Fixed ASCIIseed bytes:
  `71cb5cc833279f91c3dd0670faaad971e421b56245f001dc4d5236292af712f4`.
- Original producer result:
  `bdc348cd792079eb2426de91e4805eb7b0d5f4d5f2dae90eae948717d128299c`.
- Independent audit:
  `17cfe005749e6495a0a33fd689f4e896589a17c861fe57b8d3be77e5c02feb11`.

Exact protocol/code/source/key/corpus hashes and all traces/constraints/counters
are retained in the result. Its original audit-pending status is byte-preserved;
the separate completed audit supplies verification. No additional HTTPrequest,
external code execution, target seed/letter/language fitting or old-workspace
executable dependency. Synthetic values83..124are only named mechanical fixtures,
never analysis-corpus replacements.

All ciphertext positions zero-based/header-inclusive/half-open. All target and
published outputs were exposed before evaluation. Equality evaluation is
retrospective and conditional; entailed pairs and overlapping windows are not
new plaintext evidence or independent replications.

```text
uv run --no-project python -B experiments/public_automaton/run.py
uv run --no-project python -B experiments/public_automaton/check.py
uv run --no-project python -B verify.py
```

Original result/audit writers refuse overwrite. No fitted key cost or language
score is claimed: the fixed source seed is supplied, and the all-seed theorem
is a compatibility characterization, not a recovered seed.

After the reviewed N59/N60ledger additions and ledger-only manifest update,
`verify.py`passes14tests,24hash-pinned files and74scoped ledger entries. This
checks baseline integrity/scope, not the full solving objective.

## Full-objective checklist

| Requirement | Evidence/state |
|---|---|
|Actual complete mechanism/key|NOTrecovered; public mechanism replay and conditional seed boundary only.|
|Meaningful full nine-panel plaintext|NOTestablished; reproduced strings have no independently supported meaning.|
|Independent distinguishing solution validation|NOTachieved; controls also collapse, source replication is not a historical solution.|

All prior failures/UNKNOWNs remain unchanged. The full goal stays active; this
bounded source test does not justify closing it or declaring an overall blocker.
