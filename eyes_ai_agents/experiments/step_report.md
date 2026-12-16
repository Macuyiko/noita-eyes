# N2202. Two rules related by an equally spaced three-card cycle

All nine panels from data/corpus.json full. Previously exposed. Two frames separately, raw zero-based header-inclusive [0,end) or [1,end), with 1036 or 1027 cells. No split for prediction, no language, crib, slot count or card numbering assumed.

## Model

Initial order is any common permutation. Each distinct input chooses a fixed readable slot h. Output the card there and apply the update assigned permanently to that slot. One update A is a full 83-cycle, so number the slots along it and take A(j)=j-1 mod 83. The other update B first cycles the cards at g=(0,d,2d) in either direction and then applies A. Thus B(g[i])=A(g[(i+sign) mod 3]); all other destinations agree. Inputs may choose either update independently at key construction. Both updates can recur without limit.

Changing the starting slot of the progression is a common rotation. Spacing 83-d reverses its order after translating the origin and is included by reversing the sign. Thus d=1..41 and both signs cover every three-term circular arithmetic progression. The arcs have lengths d,d,83-2d. Sign +1 closes each arc separately, sign -1 produces another full cycle. Unequal arc lengths, two moves neither of which is a full cycle, and unconstrained card-dependent updates are outside scope.

Require the emitted card always to leave the readable set, and input equality on the 60 repeat-supported pairs from fresh_clock.ties. These are assumptions. No singleton ties. N2129 previously excluded K41 for all binary three-position layouts without ties. N2166 tested several geometries with arbitrary width, including d=1 and a rotation of d=28. This scan trades the no-tie scope for arbitrary width on the progression family.

## Physical search

step_three builds a symbolic deck of initially unknown cards. Every read selects the slot carrying the observed card, determines its tag, and enforces readability. Only the three positions where A and B differ need new symbolic cards. Shared prefixes imply identical states. After different header updates the same body prefix still implies identical choices until it reads one of the three renamed cards. Tied reads require the same slot and tag.

step_fast adds necessary route supports. Starting from each slot independently, allow either update at every time. For a tied pair, a candidate root slot of one card must have at least one root partner with a common reachable slot at the two times. step_focus also connects each read directly to its next occurrence, using the required first update at its observed slot. These shortcuts are redundant implications of the physical encoder. Pinned tests exercise the solver; direct deck replay validates models.

The same 12 additional generated keys were checked under all three encodings. Each deliberately uses both header tags, preserves the common opening up to a chosen read of a renamed card and forces different tags at that read. The regular controls use K37 and the 60 ties. These are implementation checks, not blind recovery. UNSAT results use CaDiCaL and have no separately checked proof certificates.

## Four matches suffice in part of the family

step_loop repeats the N2167 reachability argument directly on these permutations. In order, the links are E2[35] to W1[30], W4[93] to E4[90], W1[34] to W1[64], W4[87] to E4[84]. Their observed labels form 40,21,26,67,40. Starting at the initial position of each label, follow either update forward to the read, then either inverse backward from its partner's read to the next label's starting position. A closed walk is necessary for the four equalities. This relaxation ignores the guard, slot injectivity between labels and shared update decisions.

The four earliest links alone produce no closed walk in 64 of 164 cases. Counts by (sign,start) are (-1,0) 18, (-1,1) 19, (+1,0) 13, (+1,1) 14. The latest copies exclude 60. Intersecting the repeated copies in each link excludes 64. These are overlapping checks, not additional independent samples.

## Outcome and reproduction

All 164 spacing/sign/start cases are UNSAT under the stated assumptions. Eleven capped attempts were superseded by completed searches. At spacings 38,39,40 in the +1 raw0 cases, step_cube checks all four combinations of E1 and E4 header update choices, without assuming any other header classes. Their twelve branches all failed. The +1 raw0 spacing 41 run took 308762 conflicts. step_cover verifies hash coverage, success on pinned examples, and full branch coverage. There are 99 pinned runs including repeats across variants. No uniqueness or recovery claim.

Use uv run --no-project --with python-sat python -B experiments/NAME.py with the indicated arguments. Generated JSON includes input digests, coordinates and key hashes for controls. step_cover.json indexes the final evidence. Pilot budget 90000 conflicts, strengthened check 150000, sweep 135000, focus 320000, split branches 200000 each. All were feasibility checks on exposed data.

    step_three
    step_fast check
    step_fast sweep
    step_focus 4/1/0 7/1/0 41/1/0
    step_focus 9/1/0
    step_cube 38 39
    step_cube 40
    step_loop
    step_audit
    step_cover

step_audit without arguments generates the special opening tests. Its optional verify mode only covers unsplit attempts. Use step_cover for the complete check including branches.
