# N741: physical parity forces the E2 relative shuffle to be odd

**Conditional new deduction, not a decryption:** in the specific N740physical
prototype, E2[40:75)contains35normal-pair commands, so the card permutation
relating the two E2passages MUSTbe odd. N740's geometry fitter did not use this
physical prefix relation. No actual chart, key, plaintext or family exclusion.

## Observation, deduction, hypothesis

Observation from the sole full1036corpus: the four selected raw partial maps
have one connected68-label component; EVERYcell in E2[40:75)uses a label in it.
No ciphertext isomorph is here established to be a repeated plaintext word.

Model: N740CONSTRUCTION.md, pair readout reversed if deck odd. Every normal
pair command applies a3cycle then fixed swap, hence is odd; diagonal commands
apply2swaps and auxiliaries do nothing, hence are even. Of83outputs,72are normal
off-diagonal pairs,9diagonal,2aux. Each common-input relative action preserves
branch type. Since the other branches total11labels, the68component is normal.

Deduction under this model and the same four equal-input hypotheses: every
one of35intervening commands toggles parity. Thus relative E2card action odd.
This SAME-PANELdeduction does not require common reset across different panels
or an interpretation of the first symbol. Other prefix equations do assume the
common-reset recipe and the documented emit-before-update convention.

For each window j, b_j equals XOR of normal-branch indicators in the two entry
prefixes. Indicators must be constant on the observed map graph components,
and exactly72labels are normal. A weight/parity DPcounts these classifiers
exactly; an independent component-subset enumeration agrees.

793classifiers before the stutter requirement;407have odd stutter action and
are impossible by N740's8fixed-output bound. The remaining386fall into:

|E2 self bit0|E4/E5 bit1|E4/W4 bit2|E1/W1 stutter bit3|Branch classifiers|
|---:|---:|---:|---:|---:|
|1|0|0|0|97|
|1|1|0|0|93|
|1|0|1|0|99|
|1|1|1|0|97|

Counts are ONLYbranch classifications, not feasible charts, raw keys, plaintexts
or probabilities. N739's all-even ordinary-action exclusion removes NOadditional
classifiers: bit0is already always1. Do not count these as independent evidence.
The same raw coordinates and all four word hypotheses are retained; no softened
equalities, alphabet cap, hidden cell removal or actual optimizer is involved.

## Full physical examples, not just arbitrary relative maps

Two sources are generated with known83-label charts and all1036cells. The first
3commands produce9distinct headers/common[66,5]; inverse commands restore the
head, identity loops pad to33. E1aux versusW1diagonal1at33creates a3cycle before
the common stutter word. CTstutter equality pattern is explicitly conditioned
to match the actual16-cell pattern:13domain labels,10fixed and moved paths of
3and2vertices. Eight fixed labels are normal and two auxiliary. This is a
structural test construction, NOT natural text, a candidate key or independent
historical evidence. The same generation caps are used for both sources; no
post-evaluation resampling. Prefix identity loops create additional structure.

|Seed|Outer attempt|Stutter trials|Parity bitmask|Full map domain sizes|Graph component sizes|
|---|---:|---:|---:|---|---|
|741000|0|75|2|[28, 28, 31, 13]|[63, 4, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]|
|741001|0|166|7|[27, 27, 27, 13]|[60, 3, 1, 1, 4, 1, 5, 1, 1, 2, 1, 1, 1, 1]|

Other three window patterns and main-component size are NOTforced to match;
the largest components are63/60versus actual68. Future tests must use these
sources' full graphs, not force a fabricated68-label fixture. Source masks2/7
show different physically realized parity profiles. The source with even E2
action has non-normal events in its own interval; do not impose the actual
35normal-cell deduction on unrelated controls.

Independent inverse-position audit replays2072forward/decode/rewind cells,
all input ties, every relative card/output action, common header, resync and
stutter topology, and retains each true normal classifier in its exact DP.
All83symbols occur with no raw adjacent duplicates. Separate brute enumeration
matches actual and both control DPcounts;256tiny component/weight/parity oracles
pass. Changing one expected pair command to a diagonal while preserving the
entire CT/key is correctly rejected. No native solver/search or language model.

Coordinates zero-based/header-inclusive/half-open; source command cells and
actual CTcells explicitly distinguished. All actual data exposed; no holdout,
statistical significance or message-recovery claim. Generation took
0.024s; no UNKNOWN-as-exclusion issue.

ResultSHA256 `245c90fe34e55e20031d32ff540045256d116fbc513ae9a128c7bca51f3a1a75`.
AuditorSHA256 `0c05cd3d361b21dcba247b28d3776076b479551d9c2683741811982d3d17e492`.
Input/key/command/code hashes retained in result.json and full source artifacts.
The next justified question is joint all83-label chart/branch inference with
these physical parity equations, calibrated on full physical sources. Another
unchanged N740geometry timeout would not use this information.
