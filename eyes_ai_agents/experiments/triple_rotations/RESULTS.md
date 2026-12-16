# N700: rotation-only faces fit the frozen27-triple partition

The exact N699partition supports consistent cyclic orientations and rotation-
only C3face actions. No reflection is necessary. Four complete83-point
permutations replay every entry of the four partial maps and commute with one
global successor R having27three-cycles and2fixed points. This is an exact,
independently checked compatibility certificate, not a recovered cipher/key/
plaintext, update recipe or full-message history.

No partition was refitted or selected after this test. The auxiliary pair
remains the fitted[14,82] from N699, with separate S2action. The four completed
relative maps are not identified plaintext-letter operations. The face cycles
are on fitted symbol triples; literal eye/glyph rotations are not established.

## Exact test

Each triple has two possible cyclic orientations after fixing sorted labels
as a basis. If a partial relative map observes at least2faces of a source
triple, its3-face bijection is uniquely determined. Its parity e requires
`orientation[source] XOR orientation[target] = e`. With0or1knownface, either
parity can be completed, so no orientation equation is imposed.

This binary system is necessary and sufficient for C3completion of the frozen
partition. There are14equations, rank12 on27orientation variables, leaving
15free bits and32768orientation assignments. These include coordinate gauges
and choices of unspecified action completions; they are NOT32768independent
plaintext keys or replications. This is far from an identified cyclic chart.

Choose one consistent assignment, then for each source triple choose the
smallest face rotation satisfying its known edges; freely complete unobserved
parts. Construct R by advancing each oriented triple one face, fixing the
two auxiliary symbols. Direct checks establish R^3=id, exactly2fixed points,
all four actions bijective, allrawedges correct, and `R*T=T*R` on all83symbols.
The fixed partition's unknown quotient entries can remain as N699completed
them because they introduce no additional orientation equation.

## Calibration and independent verification

128fresh supplied-partition controls use2..5triples plus2auxiliary symbols,
32cases each:64genuine rotation cases with random hidden orientations,
64negatives with a forced self-triple transposition. Every tiny orientation
assignment is checked exhaustively against all possible3rotations per block.
All decisions agree. Negative certificates XOR an odd set of parity equations
with even variable incidence; independent audit checks those contradictions.
Positive completions independently replay and commute with their successor.

Independent standard-library audit reconstructs forced parities by enumerating
all6local bijections, checks the0/1knownface freedom, brute tiny orientations,
binary ranks and solution counts, raw actual maps and the unchanged N699key,
all260complete permutations (256control,4actual), orders and commuting equations.
Audit PASS. Producer0.026seconds; no native solver or worker setting involved.
This calibrates a fixed-partition exact test, not blind partition/key recovery.

All actual data and the selected partition were exposed. Sole actual corpus
remains full1036 data/corpus.json, with raw0based/header-inclusive/half-open
trimmed hypotheses E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50). Equal-input interpretations remain
hypotheses. Other stored isomorphs and complete history have not been fitted.

## Relation to earlier work and boundary

N577/N578 already fitted related84-point28-fiber actions, and frozen forecasts
failed. The present family sharpens the structure to27triples+aux2 and restricts
INTERNAL face actions to C3. N579's failed ring-rotation/reflection model
restricted the QUOTIENT order of28triples, a different assumption. No historical
fiber forecast failure is silently repaired by this compatibility result.

The surviving construction can permute27three-face cards and rotate individual
cards, with input-selected reading heads and invertible fixed updates. It
preserves perfect isomorphy and hides unobserved state. Arbitrary card/face
actions, static chart and reading heads remain undetermined; no claim of a
short intended key or explanation of all ciphertext properties is made.

- Result SHA-256: `dba435b739dbc7b3543832eab0d02e630893347bb61600d66dedc2344dd84bb3`.
- Auditor SHA-256: `34b5d9678528aed7b870099fbc78573c885bfd66aaee8a47aee93fa9b030dc76`.
- Orientation/successor/completed-action witness SHA-256:
  `fcd38eed0f41325786350269166a124813e5ce5ce508f84ac3e944466484ca7b`.
- Frozen prior partition/action key SHA-256:
  `19dba971662a49751dc8189a0657389316da18c55d9aadbf78d0206af4267f3a`.

Exact corpus/prior-result/plan/producer hashes are in result.json; audit.json
binds the witness and independent auditor. Commands run.py then audit.py with
standard-library Python -B through uv. A concrete constrained update recipe
or an independently selected prediction is needed before promoting this fit
into a solution. The Eyes remain unsolved.
