# N2144. A six-edge contradiction across the West insertion

The proposed plaintext alignment has two uninterrupted equal-input stretches.
A pairs E5[33:66) with W4[34:67). B pairs E5[66:99) with W4[68:101).
Positions are zero based, header inclusive. W4[67] is omitted. Both stretches
were previously examined. The mask was chosen retrospectively from a conflict.

Use one arbitrary bijective circle of 83. Hide the last emitted label, read
index h in 0..81, restore it, then turn by a deterministic function of h in
{0,1,-1,16,-16}. Allow fresh origins and hidden cards at each stretch,
even a separate turn table per stretch. No specific jump at W4[67] is needed.

## Why the translations start early

Throughout a stretch the right origin minus the left is a constant D.
Right rank minus left rank is D plus an error of -1, 0 or 1. Zero is
absorbing because the two next hidden offsets then coincide. A repeated
pair cannot straddle the start of zero errors. Mask E5[81] completely,
allowing its rank to coincide with any existing label. Even ignoring
possible extra repeats involving that mask, the only possible first-zero
offsets are 0,1,2 or never in A and 0,1,2,3 or never in B.

The two CP-SAT checks in clip_west.py independently exclude never. Give
the left origin initial value zero by translation. Reflect the circle,
index h to 81-h and negate turns if necessary to make D at most 41.
At each nonzero error the physical offsets are h and h+1 in one order.
The CP bit e is 1 for right minus left equal to +1. Enforce the previous
card skip comparisons directly, with free first skip. If the sign persists,
the adjacent offsets must wrap past the cut, requiring turn h+1. If it
reverses, the two positions trade places, moving the left label by the
old signed error (see N2141). Equal heads get equal turns. All ranks
except the mask are distinct for distinct labels. Both checks reached search.
Four planted persistent-error examples with pinned ranks pass, including
an initial reversal. A different encoding that timed out was inconclusive.

## The contradiction

From A offset 2 onward the right label is a fixed translation A of the
left label. From B offset 3 onward the analogous translation is B.
The following chain uses only those guaranteed tails.

    43 --(-A)--> 10 --(+B)--> 6 --(+B)--> 5
       --(+A)--> 17 --(-B)--> 31 --(-B)--> E5[81]

The sum vanishes. The endpoint must be 43. The corpus gives 76.
The saved tail-only rank witness checks that 43 satisfies every translated
tail equation simultaneously, even imposing B=A+16. This is a necessary
condition and a retrospective contradiction, not a blind prediction or
a full physical key for altered data. No conclusion about which equality
fails, other turn sets, or the 60 repeat-supported policy alone follows.

Run uv.exe run --no-project --with ortools python -B experiments/clip_west.py.
Hashes, solver statuses, path and tail ranks are in clip_west.json. No
independent solver proof logs.
