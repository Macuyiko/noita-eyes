# A conditional scalar-affine orbit obstruction

N305 showed that independent read heads weaken the fixed-observer transitivity
argument. This leaves compact constructions with one large algebraic orbit and
extra output orbits open in principle. This pass tests a particular such class:
the action on the orbit containing the primary68-label component is scalar
affine x -> ax+b over some field, under an unknown bijective coordinate labeling.
No degree83, alphabet26, language or concrete field labeling is assumed.

The precise premises are conditional: the three primary windows and the recorded
E1[33:50]~W1[33:50] stutter represent the same operation AND read-head choices
at corresponding positions, after histories whose relative states belong to
one common conjugate group action. These are not established plaintext facts.
Allowing different plaintext/read-head choices through the stutter can invalidate
this interpretation. An exact repetition-pattern match alone does not prove it.

## Key-free contradiction

The primary-window correspondence graph reproduces the known68-label component.
The stutter is a14-label partial bijection, with10 fixed labels overall and4
moved source labels. Eight fixed labels and all four moves lie within that
same component. A deterministic source witness is:

| Source | Target | Stutter requirement |
|---|---|---|
| E1[46]=13 | W1[46]=13 | fixes13 |
| E1[44]=19 | W1[44]=19 | fixes19 |
| E1[36]=26 | W1[36]=20 | moves26to20 |

All four distinct labels13,19,26,20 must be in one orbit under the primary
alignment premises. Unknown field coordinates remain distinct. If the stutter
relative element were x -> ax+b on that orbit, its two fixed points imply
(a-1)(x-y)=0. Since x!=y in a field, a=1 and b=0. It is the identity, which
cannot map the coordinate of26 to the distinct coordinate of20.

Thus **the scalar-affine orbit action and all four alignment premises cannot
hold together**. Extra labels in other orbits do not repair this witness. This
extends the scope discussion beyond N04's common affine83 action, but does not
inherit an unconditional cipher exclusion from it. No numerical key search is
needed, and the raw label numbers are not being used as field coordinates.

Within that scalar-affine candidate and the three primary-operation/head
premises, the entire stutter cannot represent one shared operation/read-head
word. Its initial differing section could instead involve different inputs or
observations before a shared suffix; this pass does not establish that account.
Higher-dimensional affine actions, nonlinear groups and other state/readout
models are outside the exclusion. In particular a nonidentity higher-dimensional
affine transformation can have multiple fixed points, so the lemma must not be
extended to all affine ciphers. No group or language is identified for Noita.

## Checks and provenance

The stutter interval is taken from the already read, hash-bound legacy handoff,
not selected by an all-window search. The only old file use here is its hash;
no old code/log is executed or loaded. Its other claims are not inherited.
The primary component is the existing N279/N305 observation, reproduced from
the sole full1036-cell corpus. The new result is this specific model-conditional
incompatibility, not a new independent repeat or plaintext discovery.

Before actual evaluation, all178 scalar-affine maps over prime fields3,5,7,11
verify the fixed-point lemma and its invariance under random coordinate labels;
their known coefficients are recovered directly from values at0/1. A damaged
five-point swap with two fixed points and a move is not any affine map. These
are mechanics checks, not blind cipher-key recovery or a field-size restriction
on the algebraic proof.

Sixteen fixed global83-label relabelings of the ENTIRE corpus preserve the
same eight fixed/four moved witnesses inside the transported component. Each
receives the same deterministic query. These are invariances, not statistical
nulls or independent evidence. All data/window choices were already exposed.

A separate checker imports no producer. It rechecks all four source partial
bijections and exact source cells, union-find components versus producer BFS,
the witnesses and all controlled inputs/keys, the178 tiny maps/damaged negative,
and source/prior/archive/code/plan/corpus hashes. All pass. Exact scope is the
model AND alignment conjunction; there are no optimizer timeouts or claimed
plaintext predictions. Raw coordinates are zero-based/header-inclusive/half-open.
All1036 cells remain loaded and unchanged, with only the named windows used.

Result SHA-256: `775bba1220a0d2fae1c992891f0bbd5a67f3cecb5e241e8f8bcfeb670135a137`.
Checker SHA-256: `085f61abd167294c0995e9c0544bcc280c2bf56ff75766bc6d506c0b0659dbc8`.
Verify: `uv run --no-project python -B experiments/affine_orbit_stutter/check.py`.
No actual key, mechanism, language, plaintext or solution is established.
