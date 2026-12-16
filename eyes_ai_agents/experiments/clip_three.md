# Three positions suffice for the hidden card

N2136 rules out any two relative positions for the hidden card at selected
times under 36 equalities. Here 153 distinct common circles and their
turn tables fit all 60 repeat-supported equalities and all nine raw[1,end)
bodies. They confine the card to slots 0,1,2 after every body read. The
raw0 header is given as the first hidden card and its initial position is
unrestricted. Coordinates are zero based, header inclusive. All data were
previously exposed. This is a sharp conditional bound on hidden positions
after reads, not the alphabet size or a recovered plaintext.

## Run one key

    uv.exe run --no-project python -B experiments/clip_demo.py

Only the standard library is needed. The example uses key 0 from the
frozen list. Its fitted numeric inputs in clip_example.json are arbitrary
indices. Each key needs all 82 visible indices. The keys have 47 to 63
distinct turn amounts.

## Construction

Measure physical ranks clockwise. Given previous output x, current y,
and previous hidden position p, the physical read slot is

    v = (rank[y] - rank[x] + p) mod 83
    h = v - [v > p].

For h >= 2 and p in 0..2 this gives v=h+1. Assign a trit T[h] in
0..2 and turn by h+1-T[h] after the read. The new hidden position is
then T[h]. For h in 0,1 use T[h] in 0,1 and turn by h-T[h]. The new
position is T[h]+[h>=p]. Both rules preserve the three positions for
every possible next input. Starting the common circle at 66 makes all
first body reads h=0 with v=0 despite different headers, so all enter
the three positions immediately.

Search only for layouts where the tied reads use h>=2. Their hidden
positions after each read must coincide across each tied group. Equating
v values gives linear equations over the field of 83 elements. Eliminate
the ranks, retaining the incoming trits and free translations as variables.
Of the 83 ranks, 54 occur in this system. clip_walk.c anneals for distinct
ranks, legal tied heads and consistent T entries. The fixed budget was
1200 seeds (2137000 through 2138199), 50 restarts of up to 50000 proposals
per seed. It found 19282 partial layouts. Residual and free-translation
equations are checked by clip_walk.py and clip_table.py.

For the intervening reads, clip_pool.py first skips transitions with
unassigned ranks, screening the remaining table constraints. Its 153
passes were completed with SAT in clip_complete.py, assigning the
remaining ranks and shared table entries. Paired unknown ranks are
constrained lazily if the simulated transition disagrees with the model.
The template fits the specified reads, leaving other reads unrestricted.
All keys were separately checked by direct physical replay. The 24
synthetic completion tests supply the true constrained ranks, trits and
partial table. They check recovery of compatible completions only.

## Discrimination

The frozen clip_complete.json SHA-256 is
2708d861c17ca5360e05b8a2fa43ab7d07da53dee1b5e47629366a78d5f9248c.
Conditional on equal inputs, infer the donor head, then emit the target
card at that index using its preceding history. Of the 94 remaining
aligned pairs in the five passages, none has a unanimous prediction.
Individual keys match 2 to 13 of those 94 pairs. On E4 to E5 raw[21,43)
the only unanimous prediction copies E4[21]=77, whereas E5[21]=33.
All keys disagree with that equal-input hypothesis there. This is
retrospective and conditional. Windows overlap and the full corpus was
available for layout selection. These keys are not an exhaustive sample.

## Search reproduction

    uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native -shared experiments/clip_walk.c -o "$env:TEMP\clipwalk.dll"
    foreach ($n in 'walk','pool','complete','calls','verify') {
        uv.exe run --no-project --with python-sat --with ortools python -B "experiments/clip_$n.py"
    }

clip_verify.json contains file and plant hashes. clip_calls and clip_verify
require the frozen key list hash. Solver or compiler changes can alter
generated keys. Keep the saved list when checking the original claims.
