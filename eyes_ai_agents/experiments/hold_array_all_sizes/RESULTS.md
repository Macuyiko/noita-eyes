# Hold-array first-hit bound: 37 inputs survive

The old N140 exclusion fixed26inputs. Testing every structurally valid size
in the same explicit local array construction does NOT exclude37inputs.

| First-cell convention | Sizes rejected for every initial deck | Sizes with a necessary slot matching |
|---|---|---|
| h0: ordinary first cell, common reset |1--36|37--41|
| h1: first cell external, common body reset |1--32|33--41|

Every size1--41was frozen before this evaluation. The upper limit comes from
needing m output indices inside83-m active slots, not from a language prior.
37is an exact boundary of this necessary test under h0; it is not a recovered
alphabet, a statistically special number, or evidence for a letter/digit map.
Surviving matchings are not dynamic key witnesses or even full compatibility.

The model is the local completion of the hold-array idea: m stationary holds,
L=83-m active slots; code p emits A[p], swaps with H[p], rotates A left1.
The initial83distinct labels may be in any common order reset across panels.
The public proposal remains incompletely specified and is not excluded as a
whole. The two first-cell policies are separate hypotheses, not observed roles.

## Why the boundary can be checked without a key search

Before a card's first output at time t, an initially active card at r has never
been swapped; its position is (r-t)modL. This must lie in0..m-1. An initially
held card H[p] requires some release step j<t giving (p-t+j)modL<m. Intersect
these necessary domains across panels. A bipartite matching enforces unique
initial positions. Each rejection has an exact Hall-deficit certificate; each
survival includes a complete matching of the relaxed slot domains.

For h0,m36, card33has no possible initial position. It first occurs at raw
E5[0],E1[58],W1[66],W3[72],E4[83]. The first forces it into active ranks0..35.
With L47, the other four first-hit constraints jointly empty that set. This
uses observed first occurrences and the explicit move rule, no plaintext crib.
The h1,m32boundary is a multi-card Hall deficit, not a claimed empty domain.
All coordinates are raw zero-based/header-inclusive/half-open. Local first-hit
time is raw index minus h; the stored source pairs retain the panel convention.

## Scope and checks

Full sole data/corpus.json is unchanged:1036cells under h0, explicitly1027under
h1. All target data previously exposed. This is a retrospective exact necessary
condition, not a blind forecast or significance test. N140's26-only prefix test
is unchanged; this is a separately frozen all-size/full-data question motivated
by the user's alphabet warning. No fixed language, numeric selector-to-letter
mapping, initial key, equality of plaintext passages or hidden group is assumed.

Before target evaluation,9984exhaustive tiny physical words (n2--5, all valid
sizes and all initial permutations, lengths0--5) retain every true first-hit
slot.41full-size supplied-key fixtures, one per m, use nine common-reset panels
of actual lengths:42476cells retain every true initial coordinate and a complete
matching. Empty-singleton/two-cards-one-slot negatives and two-slot positive
matching checks pass. Sixteen full raw-label bijections preserve all82domain
problems and decisions. These are invariance controls, not null populations.

Independent check.py imports no producer. It uses inverse-position physical
updates rather than mutable arrays; a one-token no-earlier-emission automaton
checks1690small first-hit cases against the algebraic relaxation. Actual domains
are rebuilt by translated output-index sets and minimum hold-release times,
using independent first-occurrence lookups. Every matching/Hall certificate,
all controlled domains, tiny words, supplied-key traces and exact input/key/
plan/code/result hashes pass. This validates the necessary screen, not a
blind unknown-key recovery capability or the authoring hypothesis.

The first run failed in preflight because itertools gave a tuple initial key
and encode attempted to mutate its slices. run.tuple_initial.py preserves it.
Changing only the two slices to lists fixed this before opening the corpus;
no actual result, model, range, budget or fixture selection changed. The fixed
producer completed normally in about9seconds; no search/timeout extension.

Result SHA256:f88c803fbd4bc5917a1579d9bc8b5d4b7a4845c7594672831be4f369d0cf85eb.
Exact source/key/code hashes and all82domain certificates are in result.json;
the independent audit is check.json. Run run.py then check.py with
`uv.exe run --no-project python -X utf8 -B`.

Decision: do not carry the old26-only failure over to37. Keep37--41(h0) and
33--41(h1) UNRESOLVED. No immediate key-solver expansion follows a relaxed
matching. Further effort needs a justified recovery method or construction
clue. No cipher mechanism, key, language or plaintext is recovered.
