# N2147. Cross-check the West wheel against 60 weak ties

All passages previously exposed. No new plaintext observation. Indexing raw,
zero based, header inclusive. West compares E5[33:99) against W4[34:67)
then W4[68:101). An omission removes that equality, allowing either input.
The 60 additional equalities are policies(D)[1] from fresh_inputs.py.
They are repeat-supported hypotheses. No other positions are tied except
by transitive closure. The N2146 key gives the same 6/60 matches with
and without hiding, recorded in clip_check_commute.json.

## Ordinary wheel with arbitrary turns

During consecutive matched inputs both wheels move by the same amount.
So every aligned pair in a run has the same rank displacement. Repeating
a pair of labels identifies the displacements even in different runs.
Entry phases are free. Only 11 of the 2145 two-omission sets survive
cycle equations and necessary distinctness over the field modulo 83.
All 11 fail with just three equal-input bigrams added, W1 vs E2 at
[40,42) vs [45,47), [47,49) vs [52,54), [50,52) vs [55,57).
The recurring pairs join the three displacements. Each extra equality
is among the 60. This limited check uses clip_transfer.py.

## Commuting shuffles

A single initial deck, fixed output index per input, and input-selected
position permutations that commute. Any initial panel differences must
also be in the same commuting action. No cycle length or input cap used.
During a shared run the relative deck permutation remains fixed. Express
each relative permutation in initial label coordinates. All these maps
commute, even if a different abstract generator is allowed for each run.
An edge x to y represents y = g(x). Consecutive aligned pairs get the
same g. No generator is merged merely because it agrees at one label.

Each connected component is within an orbit. Starting at a reference
label, encode a path as the integer vector of signed generator counts.
Order drops out by commutation. Two paths reaching the same label
give a relation fixing the reference, thus the entire component since
all generators commute. Reduce path vectors by integer additions of
these relations. Use only pivots with coefficient +1 or -1. No division
or prime-order assumption is needed. If distinct labels have the same
reduced path, the model fails. Different reductions can expose additional
relations. Failure to find a collision alone gives no compatibility claim.

Enumerating exactly four omissions covers fewer via superset inclusion.
Of 720720 sets, 111466 passed the first West-only screen. Adding the
original weak runs left 2351. Close the input equalities transitively
and use every implied consecutive run, including across previously
separate alignments. This left 51 sets. Reorder the same equations with
fixed seed 2147, up to 10 attempts per set. Every set yields a collision.
The snapshot records the two labels and retry index for each. The 32
generated controls preserve the required ties and have known valid keys,
16 using an 83-cycle and 16 using independent translations on an 8 by 10
grid and a separate 3-cycle. None rejected under the same tests.

This proves a lower bound of five, with no five-change witness claimed.
The result depends on the equality hypotheses. The commuting argument
does not apply to hiding the last output, general noncommuting updates,
or arbitrary private deck reorderings.

Run uv.exe run --no-project python -B experiments/clip_four.py followed
by uv.exe run --no-project python -B experiments/clip_check_commute.py.
