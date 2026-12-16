# What H1 adds around the shared nine-cell motif

H1 is E2[39:71) paired with E2[74:106). Its overlap with H5 (W1[29:57) paired with E2[34:62)) entails a 23-cell isomorphism from W1[34:57) to E2[74:97). That composition follows from the two partial maps. It cannot serve as independent confirmation.

The nine-cell pattern at E2[45:54) and E2[80:89) already contains three repeats. Extending to H1 adds exactly three matched repeats, at distances 5, 9 and 17. The 17-cell match pairs E2[39] and E2[56] (both 16) with E2[74] and E2[91] (both 42). All six repeats occur within the first 24 of the 32 cells. The final eight extend the one-to-one map with eight previously unseen pairs. The corresponding nine-cell motif occurs exactly twice each in E1, W1 and E2 in the canonical corpus. Both E2 and W1 attain three extra repeats, E1 zero.

## Conditional resampling

Freeze the six known motif copies, every occurrence of every globally repeated literal trigram, the first symbol of each panel, and both complete H3 and H5 passages. Preserve panel-specific symbol frequencies, panel lengths, and no adjacent doubles. Partition remaining material into single cells or chunks up to four cells, separated by fixed cells. Permute whole chunks of equal size within their original panel, subject to the boundary constraints. Select the largest repetition count over all intervals containing each original pair of motif copies at its original offset, allowing both ends to vary. Score each pair by length minus distinct labels minus three. Scan the same three anchor pairs in each draw. Panels without original anchors are immaterial to this conditional comparison and can be held unchanged. Coordinates are zero-based, header-inclusive and half-open. The corpus and passages were already exposed.

The first two controls leave short repeats free except where the fixed cells protect them. After inspecting the unmatched distances, a second pair of controls fixed both endpoint values of every equal pair at separations 1 through 10 and rejected new equalities at those distances. The original panel can always be drawn. The seed and generator are recorded in result.json. Each row below uses 10,000 draws. The length requirement was added retrospectively and replayed on the same draws.

| Chunk cap | Preserve short repeats | E2 scores at least 3 | Any anchor pair scores at least 3 | E2 also reaches 32 cells | Any pair also reaches 32 |
|---:|:---:|---:|---:|---:|---:|
| 1 | No | 0 | 4 | 0 | 2 |
| 4 | No | 1 | 7 | 0 | 1 |
| 1 | Yes | 516 | 718 | 64 | 175 |
| 4 | Yes | 702 | 3143 | 432 | 2023 |

A count of zero in finite simulations is not an impossibility. The ensembles differ in which original cells become chunk separators. With short repeats fixed, respectively 27 and 40 E2 cells belong to exchangeable size groups. The counts measure sensitivity to specified rearrangements. They do not account for originally discovering this motif or choosing H1 from the entire corpus, establish the historical cipher distribution, or give posterior odds for equal plaintext. Independent brute force over both endpoints checks the scoring on the three original panels and 90 perturbations. A planted pattern exercises three additional repeat matches.

## Consequence for the eight-bit test

Keep all of H3 and H5 and add only E2[54:61) paired with E2[89:96), seven cells inside H1. This already joins 49 ciphertext labels in one orbit, above the previously established maximum of 48 for closed eight-bit wiring. Of all contiguous subintervals of H1 up to length seven this is the unique one that reaches 49. The seven values on either side are all different. In isolation their equality patterns give little reason to align them; within an assumed equal-input passage their label identities strongly constrain the mechanism. H3 plus H5 alone connect 23, adding just the nine-cell motif connects 26, adding H1's first 23 connects 58, and full H1 connects 60. This smaller-premise result applies to eight bits. The nine-bit exclusion was checked under full H1 in N1026.
