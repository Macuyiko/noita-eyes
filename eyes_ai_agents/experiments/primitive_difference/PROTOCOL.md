# N17 — fixed repeated-alphabet primitive-power difference construction

## Source, relation to previous work and exact model

Lymm's public "Why83?" note explicitly speculates about primitive-root powers
of nonzero ciphertext differences and roughly three copies of an alphabet:
https://docs.google.com/document/d/1H3dpTLw8oE5TGQLsjQEk4O9tT8B106N93AH1e5-ag2c/export?format=txt
This is NOT an authenticated author clue or established Noita mechanism. Cache
the original bytes/receipt; never execute public code.

N07's unrestricted homophonic mapping of numeric delta83 already contains any
fixed discrete-log relabeling followed by an arbitrary letter map. Repeating
that optimizer with logarithm labels would NOT be a new model or independent
confirmation. N17 instead fixes the repeated alphabet explicitly, reducing the
key to a small enumerable subclass; no unknown letter map is fitted.

For each primitive root g modulo83 and offset k=0..81, let log_g(d) be the
unique e in0..81 satisfying g^e=d mod83. For a fixed alphabet A of length L,

```text
d[i] = (c[i]-c[i-1]) mod83
p[i] = A[ ((log_g(d[i])+k) mod82) modL ].
```

The offset rotation occurs modulo82 BEFORE alphabet folding; this is one
82-slot circular alphabet containing a truncated repetition of A. Do not
replace it by (e+k) modL after evaluation. Roots range over ALL40 primitive
roots, not just the note's60/22. Inverse roots already cover exponent reversal.
No arbitrary mixed alphabets, fitted homophones, state exceptions or unknown
numeric ciphertext relabeling. Body differences are nonzero because no two
adjacent ciphertext symbols are equal.

Four alphabets exactly N06's en_space,en_letters,fi_space,fi_letters, with the
same pinned resources/normalization/model. Two global header policies:
h0 includes every symbol using a common preceding c[-1]=0;
h1 treats position0 as a transmitted IV and decodes positions1..n-1.
Under h0, zero first-symbol differences make that corpus structurally invalid
for this subclass, not a solver timeout. h1 only gives body plaintext unless
the IV role is independently validated as part of a complete solution.

## Search, split, controls and falsifier

Sole analysis corpus data/corpus.json, all1036symbols validated. Canonical
positions zero-based, header-inclusive, half-open. Train on full positions
[h:floor(2*n/3)] per panel. Freeze highest N06 Markov+KL training score among
all3280(g,k) keys, breaking ties lexicographically(g,k), BEFORE suffix scoring.
Evaluate full positions[floor(2*n/3):n], not crossing panel/split boundaries.
There are no heuristic restarts or adaptive searches. Report all8mode/header
hypotheses, exact key/map/input/code/source/model hashes and frozen texts.
All target data were previously inspected; retrospective validation only.

Falsifier for a recovery method: either of two fresh plants for a mode/h fails
>=90% character recovery on BOTH training and suffix, or fails to beat constant
outputs. Then do not search Noita/controls for that mode/h; failure is UNKNOWN,
not family exclusion. Even after admission, incoherent target plaintext or no
first-place matched-control suffix score means no plaintext lead, not a broad
exclusion. No best-looking fragment or alternate key may be substituted after
evaluation. A real solution still needs complete replay and independent meaning.

32 controls use independent GLOBAL label permutations fixing0. This preserves
ALL raw equality/copy/isomorph structure, lengths, no doubles and the real
headers' nonzero status under h0. It disrupts numeric difference/exponent
structure, the restricted construction being tested. Every control gets the
same3280-key fit/selection for every admitted mode/h. No discovery p-value.

## Preflight and calibration

Before generating plants, verify both fresh resource passages exist in full.
Use the resource's reserved70–80% band (not model training); offsets3000/6000
within that band. Its first1036characters were used for older sanity checks,
but these two passages and new keys/carriers are fresh. Each plant is one
complete nine-panel set, with plaintext length n-h per panel. Do not crop or
wrap a short source; an unavailable passage is UNEVALUATED.

Draw g uniformly among40roots, k uniformly0..81. To encrypt a letter, choose
uniformly among exponents e with ((e+k) mod82) modL equal to that letter index,
and update c=(previous+g^e) mod83. For h0 previous starts0; for h1 transmit an
independent nonzero IV sampled per panel. Retry carrier draws up to100 times
to observe all83ciphertext labels, never condition on fitter output. Do NOT
require all82exponents: a passage may lack rare letters legitimately.

Mechanics checks before fitting: all40power/log bijections, repeated-alphabet
tables, forward/inverse replay, h0/h1 position conversions and tiny exhaustive
field analogues. Compare compiled key scores/selection with full scalar scores
on tiny planted examples. After key freeze, require exact plaintext suffix
accuracy; key identity is diagnostic, not required if compatible keys agree on
all observed cells. A planted map/key is not Noita evidence.

Seed2026102716; mode adds10000*mode_index; header adds1000*h; plant adds100+i;
global control permutations use base+400+i shared across modes/h. Fixed budget:
16planted fits and, only upon admission,8real plus256control fits,3280keys each.
No cipher/key budget or alphabet expansion after evaluation. Language sanity
checks/constants and source/model hashes remain N06's fixed ones.

Independent checker imports no optimizer, regenerates sources/keys/carriers,
uses independent modular arithmetic and scalar language counts, verifies every
selected frozen key, complete suffixes, search transcript hashes/tiny exhaustive
agreement and matched budgets. Preserve earlier N07/N08/N13/N14 outcomes.
Record results/ledger and run python -B verify.py. No calibration, replay or
score alone completes the overarching puzzle-solving objective.
