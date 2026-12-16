# Short trajectory certificates force three false matches in regular blank models

N843 strengthens N632/N842 with much smaller premises. For a common initial
tile layout and fixed group-translation blank moves:

- E2 inputs at raw59 and94 must differ.
- E2 inputs at raw60 and95 must differ.
- E4 raw[70:77) and W4 raw[73:80) cannot be identical input words.

Thus **at least three of the listed direct input equalities must be false**.
The E2 self-word and E4/W4 word interpretations each fail separately; the
E4/E5 word is unresolved by this particular necessary test. These are
model-conditional deductions, not established plaintext facts or a reason
to distrust the observed ciphertext isomorphs themselves.

## Model and why a relative map is uniform-cycle

Give the initial blank token0 and tile c's initial-position token c+1. The
unknown initial chart q sends these distinct tokens to distinct physical
positions. Ciphertext alone determines every before/after blank-position
token by swapping the emitted tile with blank.

In a group-position model, an input right-multiplies the blank coordinate by
one fixed element. During an equal input word, two blank coordinates evolve
as a*w and b*w, so one constant left translation g=b*a^-1 maps one trajectory
to the other. A left translation has no nontrivial point stabilizer: fixing
one coordinate forces g=identity. A closed k-cycle forces g^k=identity;
every other orbit must therefore close at k as well.

The proofs below use only cancellation and injectivity, not the84-element
Sylow/quotient argument. They apply to regular group translations of any
order with the same common-chart/emission premises. They do not apply to
arbitrary state-dependent moves or nonregular frame actions.

## Two one-cell E2 contradictions

The following are initial-position **tokens**, not ciphertext numbers or
numeric coordinates. Each row is reconstructed directly from ciphertext:

| Corresponding raw cells | Before blank tokens | After blank tokens |
|---|---|---|
|E2 59 / E2 94|46 /16|30 /30|
|E2 60 / E2 95|30 /30|27 /63|

If inputs at59/94 were equal, the same right translation would take two
distinct starting coordinates to one destination, violating injectivity.
If inputs at60/95 were equal, it would take one starting coordinate to two
distinct destinations, violating determinism. Each assertion is impossible
individually, without any other repeated-input premise.

The raw60 contradiction also rules out that equality for a more general
head rule determined only by input and current blank position, independent
of board arrangement. Such a rule must use additional information if the
equality is true. This is not a general claim that the unknown cipher needs
a separate hidden variable: its board state or another controller could
supply that information, or the equality hypothesis could be false.

## Seven-cell E4/W4 contradiction

Assuming only E4[70:77)=W4[73:80), one relative left translation must contain:

| Token edge | E4 raw cell | W4 raw cell | Phase |
|---|---:|---:|---|
|35->44|73|76|after|
|44->35|76|79|after|
|57->58|71|74|after|
|58->37|70|73|before|

The two-cycle forces g^2=identity. The path57->58->37 then forces
q(57)=q(37), contrary to their being distinct initial slots. Consequently
at least one of these seven direct input equalities is false in the model.
This reuses the token structure behind N795's projective obstruction but
adds the regular-translation deduction and a shorter subword premise.
The before-cell70 observation removes the need to assume input equality
at69. It is not an independent ciphertext signal from N795/N632.

These three clauses use distinct direct equality assertions, so the two
forced E2 inequalities plus the E4/W4 disjunction give the lower bound3.
They do not identify which E4/W4 cell is unequal or show that three mistakes
suffice for any complete key. A whole repeated-word interpretation and one
cell equality are different units of relaxation.

## Exhaustive interval analysis and validation

The same three trimmed word families as N632 are examined: E2[40:71)~[75:106),
E4[58:90)~E5[59:91), E4[69:102)~W4[72:105). Every nonempty aligned subinterval
is checked in each raw0/1/2-external framing:4755 actual intervals. No new
plaintext ties or headers-as-truth assumptions are introduced.

All framings give the same counts:

| Word family | Bad intervals | One-cell bad matches | Interval-clause error lower bound |
|---|---:|---|---:|
|E2 self|251|59/94,60/95|2|
|E4/E5|0|none|0|
|E4/W4|124|none|1|

All1125 bad-interval certificates are a closed-cycle-plus-too-long-path defect.
The code also checks nonfunction/noninjectivity, mixed closed periods and
periods not dividing84; those types do not supply the actual results here.
Absence of the simple defect is not a valid-chart or full-key witness.

Each bad interval supplies a disjunction of unequal direct inputs. For each
word/frame, a hitting set covers all recorded clauses and a disjoint interval
packing has the same size. The minimum number of errors needed to hit these
recorded clauses is therefore exactly(2,0,1), total3. This is an exact result
for these necessary clauses, not the full model's minimum error count or a
statistical truth ranking. The many overlapping intervals are not replications.

The three fresh C84 controls from N842 undergo the same4755 interval checks.
Every transported token edge agrees with its true constant translation;
none has a defect. Independent inverse-position replay checks3081 moves.
All12248 restrictions of uniform-cycle permutations at n3..6 pass, and all243
partial injective maps at n3/4 are compared against full uniform-cycle
extensions;106 certified negatives have none. An independent auditor checks
all actual token-edge occurrences, tests possible uniform periods by repeated
map application, and verifies every hitting/packing certificate. PASS.

There is no solver, timeout, unknown-key fitting, language, held-out prediction,
historical cipher or solved-puzzle claim. No previous reports are rewritten.
The common initial tile chart remains a premise; unrelated panel layouts,
board-dependent movement and other read/update rules are outside scope.

All1036 cells of sole data/corpus.json are loaded, SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates are zero-based/header-inclusive/half-open. Payload index is
raw minus the explicitly named offset0/1/2. Exact input/source/code/certificate
hashes are in result.json/audit.json; every actual/source structure was exposed.

```text
uv.exe run --no-project python -B experiments/blank_semiregular_intervals/run.py
uv.exe run --no-project python -B experiments/blank_semiregular_intervals/check.py
```
