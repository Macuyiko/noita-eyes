# N30 — key-independent bound for a synchronous additive wheel

## Model, distinction, falsifier

Test one bounded family motivated by the classical additive-wheel construction,
NOT a new chosen keystream recipe:

    (q(cipher_panel[i]) + K[i]) mod83 = plaintext_position_panel[i] in[0:L)

q is ANY permutation of0..82. K[i] is completely arbitrary but SHARED across
panels at the same zero-based position. L<=30, the maximum of the already named
EN/FI space/letter alphabets, with a contiguous active window; arbitrary character
assignments/repeated characters within that window are permitted. A common
initial phase is absorbed into K. All first symbols included as ordinary text.
No panel-specific phase/key, skipped header, noncontiguous carrier support,
plaintext-dependent keystream, free realignment or glyph-order exception.

This is NOT N27expanded after failure: it trades a smaller predeclared cap30
for an UNRESTRICTED shared keystream, rather than its fixedstep/L<=41family.
It is not a particular rotation, Vigenere period or Solitaire seed. Any K is
allowed; no keystream generator, key or language optimizer is searched.

Construct a graph joining two distinct raw labels if they occur in different
panels at the SAME training position. Under the model their qcoordinates differ
by one of -29..-1or1..29mod83. Thus every vertex has degree<=58. A vertex with
59distinct neighbors is an exact impossibility certificate for EVERY qand K
under this cap. If no degree violation occurs, report UNKNOWN/SURVIVES_BOUND,
not compatible, recovered or excluded. This is a necessary, not sufficient test.
Record the observed maximum degree and consequent necessary lower bound
ceil(degree/2)+1on active-window size; do NOT fit a different cap afterward.

## Data, split and exposure

data/corpus.json is the sole analysis corpus; load ALL1036symbols unchanged.
Coordinates zero-based, header-inclusive, half-open. Build training graph using
only each panel's first floor(2*n/3)cells (688total), pairing panels at positions
present in BOTH training prefixes. All Noita values previously exposed; this
is retrospective. Reserve348suffix cells; no key fitting/predictive plaintext
claim occurs. If training rejects, do not optimize on suffixes to rescue it.
Record full-corpus hash, prefix lengths/graph hash and literal edge witnesses.

For a target violation choose deterministically the smallest label with degree
>58, its first59neighbors in numeric order, and the lexicographically first
panel-pair/position witness for each edge. This is a certificate, not a set of
independent statistical supports. No plaintext equality or crib is assumed.

## Calibration, controls, recovery boundary and budget

Before target test:
- 64tiny n5/L1or2cases: construct two-panel streams; exhaustive all120qand
  all five phase values at each column decide exact compatibility. Every
  degree exclusion must reject under the full oracle; survivors may still be
  impossible and MUST remain UNKNOWN. Include32known-compatible plants.
  The first tiny case is a three-cycle at n5/L2: degree2passes the bound but
  the full circular-embedding oracle rejects, explicitly testing this boundary.
- 32small boundary pairs at n7/L3: compatible degree4star vs degree5star
  impossible graph. Independent complete oracle verifies both and no off-by-one.
- 32full1036cell positive plants: random shared q; first16useL26,other16L30;
  random shared K with each step chosen in[L:84-L), making raw doubles
  impossible for ANY allowed plaintext index. Random plaintext positions,
  no resource text or key replacement. Validate literal cyclic-wheel replay,
  true q/Kcompatibility and training-degree bound. This is NOT unknown-key
  recovery calibration; degree certificates need exact proof/oracle coverage,
  and a surviving graph never identifies a key or meaningful plaintext.

16global raw-label permutations preserve all literal copies, equality/isomorph
patterns, lengths, histogram shapes, raw alphabet and no doubles. Because q is
arbitrary, this family is exactly invariant to those renamings. Apply the SAME
graph/bound/certificate budget; agreement is a mechanics check, NOT significance.
No control resampling or alternative null/threshold after evaluation.

Seed2026102729;tiny RNGbase+index; boundarybase+100+i; fullplantbase+200+i;
control permutationbase+400+i. Budget:17target/control graphs,64tiny oracles,
32boundary pairs and32full-size positive gates. ZERO q/K/language fitting.
Independent checker imports no runner/optimizer: literal same-column edge
enumeration, direct 59-witness validation, exhaustive tiny/boundary q/phase
oracle, physical-wheel plant replay, source/key/code hashes/control regeneration.

No exact exclusion beyond the named shared-phase/contiguousL<=30family. A
surviving bound is UNKNOWN, not a reason to change cap, phase or schedule.
Preserve reports, append ledger, run python -B verify.py. The full solution
objective remains evidenced mechanism/key, all9meaningful panels and independent
distinguishing replay; no graph test or baseline verifier substitutes for it.
