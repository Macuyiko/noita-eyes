# Binary feedback with a finite-alphabet lower bound

Exploratory compact numeric model (not a creator clue):
c_i=((p_i XOR c_(i-1))+K) mod83, fixed K0..82; plaintext codes p_i belong
to one unknown fixed subset S of7-bit values0..127. No letter assignment,
English statistics, clock, hidden alphabet reordering or prior plaintext
alignments. This is distinct from numeric linear-mod83 feedback in N123.

Exact inverse relaxation: z=(c_i-K) mod83. Before reduction the XOR value
can only be z or z+83 (the latter only when<=127). So candidates are z XORprev
and optionally (z+83) XORprev. If there is exactly one, that input code is
FORCED into S. Count distinct forced codes for each K. This is a LOWER bound,
not the exact smallest alphabet after all ambiguous choices. Report all83
counts and compare declared alphabet caps26,37,41, without choosing a new cap
after evaluation. If a cap survives status UNKNOWN, not compatible/key recovery.

Use sole full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only necessary body-internal prefix transitions: current fullpos[2:floor(2*n/3)),
670 pairs. This leaves first-cell and initial-body-state interpretation free.
All1036 loaded,348 later transitions unused for exclusion; no silent truncation.
Zero-based/header-inclusive/half-open, each pair identified by current raw pos.
All target data previously exposed. No blind prediction or language inference.

Budget83 offsets/670pairs, one run. No XOR-mask/counter/order/word-size/modulus
extensions after result. Control N242 prefix-bigram-preserving corpus uses
same full83-offset procedure; identical bounds are EXPECTED because the test
depends only on pair support. This is mechanical invariance, NOT a null or
positive/negative statistical comparison. No p-value.

Recovery before actual:3 shape-matched supplied-input plants K0,17,82 and
S={2,4,...52}; invert each emitted pair, intersect S to recover its actual code
uniquely. Reject adjacent raw repeats during fixture generation only. True-K
forced set must be contained in S. This is supplied-key mechanics, not unknown
key/language recovery. A small exhaustive7-bit preimage check and independent
forward enumeration must validate all forced-code witnesses. No optimizer.
