# N662: all affine bank/rank-parity routing rules fail conditionally

**Independently certified finite-family exclusion.** With shared initial
card-to-pile membership and the three primary trimmed repeated-word hypotheses,
none of the eight affine routing functions can generate the Eyes under the
following two-pile front-insertion mechanism:

```text
input(b,r): emit the unique card at zero-based rank r in pile b
insert it at the front of pile a*b XOR s*(r mod2) XOR c
```

Here a,s,c are fixed bits. Only the emitted card moves. No alphabet cap,
known initial orders, fixed pile lengths or first-appearance bounds are used
in the proof. Within-pile initial orders may vary by panel. The current result
is for retained start raw0. N661 separately covers odd-rank transfer at starts
0/1/2; other framings for this whole family are not asserted here.

This does not establish that the word hypotheses are true, exclude general
GAK/XGAK, or decode any text. The cipher remains unsolved.

## The finite classification

The ID is4*a+2*s+c. Exchanging the names of both piles changes c to
c XOR a XOR1, while preserving physical ranks, valid operations, common
membership and input-word equalities. Thus IDs0/1 and2/3 are equivalent pairs,
leaving six distinct cases. This identity is checked over every bit input;
the equivalent cases are not counted as independent evidence.

| ID | Destination | Result | Proof |
|---:|---|---|---|
|0,1|always one fixed pile|excluded|explicit XOR contradiction|
|2,3|rank parity, or its complement|excluded|centered coefficient25 exceeds remaining total23|
|4|source pile (always stay)|excluded|explicit XOR contradiction|
|5|opposite pile (always cross)|excluded|explicit XOR contradiction|
|6|source XOR rank parity (odd ranks cross)|excluded|coefficient26 exceeds remaining total24|
|7|source XOR rank parity XOR1 (even ranks cross)|excluded|coefficient28 exceeds remaining total6|

The stay/always-cross/odd-cross cases are known-model checks against N629,
N656 and N661, not new independent discoveries. Destination-from-parity and
even-rank crossing are new target scopes. Each proof finishes in round1 of
the frozen20-round recognizer. No native solver is used in target inference
or independent certificate verification.

## Assumptions and necessary equations

The input-word hypotheses are only offsets1 onward in:

- H1 E2[39:71)~E2[74:106).
- H2 E4[57:90)~E5[58:91).
- H3 E4[68:102)~W4[71:105).

Raw coordinates are zero-based, header-inclusive, half-open. No stutter,
Caboose, crib, language or numerical key interpretation is supplied.
All1036 corpus symbols are retained in analysis. All were previously exposed.

A card's source pile is its initial bit or its previous post-output bit.
If s0, every output obeys post XOR a*before=c. If s1 and the card has appeared
before, let S be the distinct cards since its previous output and m=|S| mod2.
Its rank counts S cards currently sharing its pile. The exact necessary
bank/parity recurrence is:

```text
post XOR ((a XOR m)*before) XOR XOR(post[last[d]] for d in S) = m XOR c.
```

When s1, first-appearance post bits remain free, making this model weaker
than a full physical key. Equal inputs imply equal pre- and post-output pile
bits. Whenever both aligned cards appeared before, their exact rank equality
supplies N661's integer linear equation on current pile bits. Its mod2
consequence is also added explicitly to the XOR system.

These are necessary constraints. A verified contradiction excludes the
corresponding physical mechanism. A stalled recognizer would not establish
compatibility; no such status is relabelled as a negative. First-appearance
orders, valid ranks and meaningful plaintexts are not being counted or fitted.

The N661 proof engine is reused unchanged: full XOR reduction, certified
equal/opposite substitutions and centered integer sign bounds, at most20
rounds. Its registered original/pairwise integer combinations are retained.
The three integer contradictions here each use a single ORIGINAL rank equality;
no pairwise combination or expanded inference budget was needed. IDs2/6 use
the first equality E2 raw47/82; ID7 uses original equality10. The complete
proof chains, not just the final inequalities, are checked by the audit.

## Controls and independent audit

Before target evaluation,66,624 exhaustive three-step traces cover3/4 cards,
every ordered two-pile split and all eight maps. They verify exact repeated
ranks, generic routing equations, known-input inversion and the bank-name
identity. The inverse takes the destination front and restores source rank r;
operations require valid realized ranks and are partial, not total maps for
all possible pile lengths.

Six fixed fresh full-length sources use seeds662000+ID for canonical IDs
0,2,4,5,6,7, common random41/42-card splits and ranks1..8 drawn once.
They copy the same three words. Source-only flow constraints keep piles
at size>=17. Generation uses16 workers,10 seconds, first feasible assignment
and random bank hints. All six succeed with no retries/resampling. Every true
bank trajectory satisfies all original and derived equations. These are
invariant controls, not recovery tests or statistical nulls.

The independent audit imports no producer. It:

- Repeats all66,624 traces with a different bank-assignment/order/input-choice
  enumeration, checking physical inverse and the complete finite bank-name map.
- Regenerates source deck/rank draws, replays6,216 retained source cells by
  card positions, and checks exact inputs, pile sizes, no adjacent doubles,
  copied words, isomorphic output patterns, truth bits and key/input hashes.
- Reconstructs target/source equations using literal recency scans and direct
  same-pile indicators rather than producer's simplified XOR expression.
- Checks every XOR/integer proof step through the independent N661 verifier,
  including exact row combinations, substitutions and final contradictions.

Audit PASS. Source generation alone uses a native solver; target proofs and
verification do not. No physical target key, plaintext, historical mechanism,
held-out prediction or significance is claimed.

## Boundary

This closes the affine/XOR half of the sixteen Boolean functions of bank and
rank parity under the stated front-insertion/reset/word assumptions. Nonlinear
functions containing the bank-times-parity term, other-card movements, other
readouts, different initial membership or changed word hypotheses remain open.
This record does not justify moving automatically to larger rank moduli or
arbitrary routing tables as if they were supported by the ciphertext.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/affine_rank_routing/run.py
uv.exe run --no-project python -B experiments/affine_rank_routing/audit.py
```

Receipt SHA256:
987203ef59cb6025fdc93f46b28df7d7867c86278ff968a2f7aee3d1fd443d78.
Independent audit SHA256:
4e5660c487ff98aaa03478eb1c75c8cbe2beb6de63ade6aea84ee96cc2f8f115.
Exact corpus, source/input/key, model/engine, code and plan hashes are in the
JSON artifacts.

Later follow-up: [N664](../pile_rank_relaxation/RESULTS.md) proves a stronger
routing-free contradiction for the same raw0/reset/word scope. Fixed affine
routing formulas are unnecessary for that obstruction.
