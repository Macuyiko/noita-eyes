# N133: verified counterexample to two-reference pin certification

A coordinate that shifts with the chosen reference need not be determined.
The two-solve/unique-position criterion read in N132 is insufficient as a general
proof of key-coordinate determination. This is a logical counterexample under
canonical free-zero solving, not a replay of the external GFSystem API or a
verdict that the repository's16particular actual pins are wrong.

Over GF83, use raw coordinates ref and x plus a free auxiliary u:

    x - ref - u = 1.

With free u=0, a reference pin0 gives(ref,x,u)=(0,1,0); a reference pin7 gives
(7,8,0). Both raw coordinates shift by7 and their first-solution positions0,1
are distinct. The tested criterion therefore exports x=1. Yet at fixed ref=0,
(0,2,1) is also a valid solution. Both raw assignments are injective and extend
to full83-position permutations. Exhaustion of all6889(x,u) pairs finds82
injective alternatives. Thus x is not forced, even with an injective extension.

After reference fixing, the homogeneous nullspace has basis(0,1,1): moving along
it changes x and u while preserving every equation and the gauge. The correct
linear-space criterion checks every basis vector; it exports only ref. A
coordinate is forced exactly when its component is zero in every nullspace
basis vector. With additional AllDifferent or other nonlinear restrictions this
remains sound but can be incomplete; it is not a complete key-feasibility solver.

The fixed rule and nullspace filter were also compared on192seeded gauge-
invariant GF3/GF5 systems. The two-reference criterion false-pins in41systems.
The nullspace filter matches exhaustive forced-coordinate enumeration in all192.
These are correctness oracles, not independent cryptanalytic replications or
statistics about actual Noita pins. Source/query/model assumptions were not
retuned after evaluation.

The independent checker imports no producer or foreign source. It enumerates
67776small-system assignments, checks complete affine-basis spans at both
reference values, verifies the6889-pair main case and two full permutation
witnesses, regenerates every source system, and rejects three damaged
certificates. Exact source/protocol/code/input/witness/report hashes are retained.

No actual Eye values, plaintext alignments, cribs, key positions, language or
cipher-family exclusion were inferred. The sole full1036corpus remains unchanged.
This result prevents adopting an insufficient inference rule; it does not solve
the puzzle or show that every exported pin in a particular application is false.
