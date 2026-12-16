# N2217. The cost of changing between the two shuffles

Use the exposed N2213 template and the 202 N2215 guarded masks with ordinary common prefix. Raw zero-based [1,end), W1 E2 E1. Fit only. A and B move old slots to new slots. Count arbitrary transpositions needed to transform one move into the other, separately from the number of differing destinations.

Write P for the W1 to E1 card correspondence before raw 29, Q before 51, and delta for Q composed with inverse P. At a differing step with pre-move label-to-slot maps W,E, the correspondence changes from inverse(E) W to inverse(E) inverse(moveE) moveW W. The left multiplier is a conjugate of the relative move or its inverse. Each change thus has the same support size and transposition cost.

## 148 schedules with two changes

The first change gives P, the second delta. Their combined supports must include all 15 endpoints in N2216 and both include 51. If each size were eight there would be no other overlap. P must move U = {20,26,51,25,40,54,65} and exactly one extra x from V = {31,59,5,77,24,64,3,79}. Delta would move 51 and V minus x. But delta(51)=31 forces x different from 31. Every other member of V is in a required Q edge y to z wholly within V. If x=z, P(y)=y, so delta must move x to have it as image of y. If x=y, P(x) is in U and cannot equal 51 because P(26)=51. Delta fixes that image and cannot send it to z. Hence at least nine differing destinations. The script also enumerates the eight support choices and completions.

## Transposition bound

Draw the nine nonidentity edges in N2216 as undirected edges. They form six trees on 15 labels. A graph containing all swaps in the successive left multipliers must connect every pair of endpoints of each tree, because products cannot move across components. At least nine swaps are required in total. Equality forces exactly these six components and no other involved labels. Thus two changes cost at least five swaps each.

For three changes (54 schedules) three swaps each would attain equality. By N2216 at least six destinations differ, so these must be three disjoint swaps each. Enumerate the 151 possible matchings of three pairs internal to the six trees. Of their ordered triples, 126 satisfy every read pair in [29,50) and [51,57). Impose the cumulative correspondence just after each differing move, including the intermediate correspondence during the first variable field. Use the N2216 forward/inverse slot closure, common deck, action consistency and unreadable landings. All 54 times 126 = 6804 fail at this stage, before checking shared physical swap positions. Therefore these schedules require at least four swaps each. This does not exclude other changes of six destinations such as a six-cycle.

A weaker check fixes only the 68 outside labels in the two correspondences at raw 29 and 51. It rules out 30 of the 54 and 96 of the 148 under this additional restriction. It alone does not explain the complete triple exclusion.

## Audit

Compile phrase_relative.cpp with g++ -O3 -fopenmp -static into tmp/phrase_relative.exe then run python -B experiments/phrase_relative.py. Twelve deterministic generated examples with a common guarded shuffle and a three-swap variant pass with known change maps. This is a consistency check, not blind recovery. The JSON includes source and input hashes, ordered changes and statuses. The first 12 rows cover controls. The penultimate row gives the weaker check in N2215 guard_filter order. The last row uses mask-major then triple order. Zero means conflict during initialization or cumulative map closure. Three means the requested checks passed, without proving a key. Later physical swap checks are unnecessary for all target triples. No timeout or frequency inference.
