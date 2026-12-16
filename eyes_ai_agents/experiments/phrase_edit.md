# N2212. Three substitutions and a repeated 23-cell passage

Previously exposed. Only data/corpus.json full. Raw zero-based header-inclusive coordinates. All intervals half-open. W1 and E2 bodies used to select the template. E1 was known beforehand, including the offset 28 repeat and stutter, and is a retrospective extension. No independent prediction.

## Why these lengths

The repeat-supported interior at W1[34,57) recurs at W1[64,87), E2[39,62), E2[74,97). The cross-panel shifts are +5 then +10. The full length difference is +15. Test a shared input string with one contiguous field replaced in each of the three intervening regions, each time growing by five, disjoint from the proposed common interior. The start of the first field may precede the first difference. Assume equal body inputs at raw [1,25) and different at 25, consistent with a shared deterministic start. The primary hypothesis replaces the same sequence X by the same Y three times. Empty X allowed. No alphabet, dictionary or language. Every equal input substring must have the same internal ciphertext equality pattern, as with fixed-position readout followed by an input-specific position permutation. This test is necessary only. Mechanisms carrying extra history can violate it.

Only one of 1620 boundary sets survives, independently reproduced by comparing all substring return codes. Its decomposition is

    W1  A  X  B  P  X  C  P  X  D
    E2  A  Y  B  P  Y  C  P  Y  D

Lengths A=24, B=5, P=23, C=3, D=12, X=4 and Y=9. X starts at 25,57,87 and Y at 25,62,97. These letters stand for unspecified strings. No plaintext characters recovered. Symbols not equated by the template are allowed fresh identities. No actual permutation key established.

Sensitivity: requiring the 25-cell P beginning two cells earlier leaves 0/812. At nine cells there are 20/28984. With three independent replacements of possibly varying sizes, the 23-cell test instead accepts 10500/1377000, with one minimum total deleted size of ten at (25,4),(57,3),(87,3). Six constructed keys check acceptance of known substitutions.

## Controls

Keep W1 before 87 and E2 before 97 fixed, randomize tails with their own histogram, no adjacent repeats and unchanged internal equality patterns on W1[33,96) and E2[39,106), including all comparisons across the two copies within each such interval. Preserve H5 and H6 automatically. This is a strong conditional null about the remaining tail evidence. The 1620 possibilities reduce to four by tests wholly fixed under these permutations. Each draw checks all four. Among 1000 controls, 391 admit a fit, 224 have a unique fit and 107 give precisely this unique fit. In 228 the final 12 cells have the same pattern across panels. Actual final 12 are all distinct in each, hence there is no specific symbol prediction there. These descriptive counts do not account for exploratory selection of the model.

## E1

The common pieces total 90 cells. E1 has 98 body positions, leaving eight cells for three fields. Even permitting different field contents, all 45 nonnegative length partitions fail intact. With fresh exceptions in the E1 common pieces after A, at least two are required. For each implied repeated substring whose endpoint equality differs, break one E1 match somewhere inside either occurrence. Exhaustive hitting sets attain two only at (4,1,3), (4,2,2), (4,3,1).

The observed 28-step recurrence suggests (4,2,2). Further assume the two length-two fields coincide, both E1 copies of P differ from P at the same one offset by the same new character, and the same A,B,C,D remain. Of the 23 offsets, ten survive, at E1 raw 41..50 and the corresponding position 28 later. Additionally identifying E1 and W1 inputs on [37,50) leaves only 50 and 78. The literal reunion by itself does not prove that premise. This is a conditional place to check a proposed decode. The need for an alteration in E1 weakens the single-template story.

Run python -B experiments/NAME.py for phrase_edit, phrase_check, phrase_control and phrase_e1. JSON files include hashes and raw results.
