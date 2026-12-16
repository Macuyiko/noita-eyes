# N2235. Uniform swap, arbitrary keys and timestamp shuffles

All nine panels previously exposed. No plaintext equality assumptions.
Zero-based header-inclusive coordinates. From the same deck emit the
card at the current input slot. Swap the previous and current input
slots (skip at the first read) then rotate right S. The previous index
is remembered as an integer, without rotating it. No rule may produce
a double for any consecutive inputs. This requires and suffices that
the allowed heads H be disjoint from H+S, since all pairs are allowed.

## Unknown order is still open

lag_slot.py encodes all nine raw [1,end) tapes using 37 consecutive slots,
sharing the reset and nodes for identical ciphertext prefixes. Each slot
stores a seven-bit label. One-hot current and previous indices condition
the actual exchanges. The necessary lag-2 and lag-3 implied input
relations from N2234 are redundant clauses. Run with uv run --no-project
--with python-sat python -B experiments/lag_slot.py.

Each of S=37,38,39 reached 30000 conflicts on the target and also on an
independent planted permutation with the same ciphertext prefix tree.
All three planted permutations passed when given as assumptions, with
full re-encryption. Blind runs preceded pinned runs in the recorded
experiment. An exploratory run that pinned first reused the answer
and was discarded. These are UNKNOWNs for the arbitrary-deck question.

## Exact restricted search

For each integer seed in [1514764800,1640995200) use the glibc rand
sequence defined in lag_seed.cpp, one call per step of descending
Fisher-Yates on labels 0 through 82, starting with rand() modulo 83
and finishing with rand() modulo 2. Try both deck-by-slot and inverse
permutation interpretations. No burn-in beyond the standard generator
initialization. Test both [0,end) and [1,end) and S=1 through 82.

With a known deck, the next input must be the current position of the
observed card. Mark each such position. Encountering a marked position
at distance +S or -S from it contradicts the guard for any H containing
the inputs already used. There is no assumption about the size or shape
of H. A common starting cut translates every input by that cut and leaves
the test invariant. Reflection is covered by replacing S with -S and
reflecting H. The zero shift fails the guard for any nonempty H.

E1 is the prescreen, then every other panel from the same reset retaining
the union of marks. No other panel is needed for an E1 contradiction.
Depth counts accepted cells, excluding the one that fails. The C++ search
uses unrotated arrays and accumulates the rotation offset. The Python
checker physically rotates the deck, checks maxima at both bounds of the
seed range, and replays the reported deepest paths. Four positive examples
use the corpus lengths and prefix trees, private generated sparse 37-slot
alphabets and known seeds. Each is recovered by the same exhaustive
rotation and convention search over a local 1024-seed interval containing
that seed. These are code controls only. No rarity inference is made.

Compile lag_seed.cpp using g++ -O3 -march=native -fopenmp -static to
tmp/lag_seed.exe. Supply lag_seed.make_input(D,lo,hi) as stdin saved
in tmp/lag_seed1640995200.in. Save stdout to tmp/lag_seed.txt. Run
python -B experiments/lag_seed.py to audit and write lag_seed.json.

## Result

Zero E1 completions among 41,403,571,200 configurations. Direct order
reaches 53 reads from raw 0 and 52 from raw 1. Inverse order reaches
49 and 54 respectively. One deepest inverse raw 1 attempt, seed
1611171983 and shift 53, needs slot 73 at E1[43] and slot 20 at
E1[55]. Since 20+53=73 the two cannot both be allowed by the universal
guard. This is a contradiction even though the observed reads are
separated. Without a universal guard this argument does not apply.
Other key generators, arbitrary initial orders and other update laws
remain open.
