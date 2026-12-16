# XOR feedback: too many mandatory input codes

The frozen rule `c[i] = ((p[i] XOR c[i-1]) + K) mod 83`, with
one common offset K in 0..82 and fixed seven-bit input codes, requires
at least **99 distinct input codes** on the tested prefix transitions.
Across all 83 offsets the forced-code lower bounds range from 99 to 113.
Thus none of the predeclared alphabet caps 26, 37 or 41 survives.
This excludes this exact numeric model at these caps, not XOR ciphers generally.
No key, language or plaintext was recovered.

This was a compact programmer-style construction hypothesis, not a creator
clue. A reason it is interesting independently of fitting is that K=0 with
nonzero even input codes guarantees no adjacent equal outputs: if the output
equalled its predecessor c, the unreduced XOR would have to be c or c+83.
The first requires input zero; the second changes parity, requiring odd input.
That observation supplies a toy no-repeat mechanism but does not rescue its
failure on the actual numeric corpus. It is an explanatory observation after
evaluation, not an additional fitted test.

All 1,036 corpus cells were loaded. The necessary-condition test uses 670
within-body transitions at current raw positions [2:floor(2*n/3)) per panel;
the 348 reserve transitions were not used to exclude this model. Coordinates
are zero-based, header-inclusive and half-open. All target data had previously
been exposed; this is not a blind forecast. The first-cell and initial-body
state interpretation is left free. The bound counts only uniquely forced codes;
it does not solve the ambiguous-code minimum-cover problem.

The full 83-offset procedure on the predeclared N242 segmented Euler control
gives identical bounds, as expected for a statistic depending only on directed
pair support. This is a mechanical invariance check, not a statistical null or
p-value. Three supplied-key 26-code fixtures recover every input uniquely
given their known alphabets; this is not unknown-key recovery. The producer
also checked all 125 cases of a small-modulus analogue before evaluation.

`check.py` independently builds preimage tables by forward enumeration of
all 128 input codes, checks every offset's forced set and its exact witnesses,
the control counts and all fixture transitions. It imports no producer code.
Fresh audit: PASS. No model extensions or additional search followed evaluation.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/xor_feedback/run.py
uv.exe run --no-project python -X utf8 -B experiments/xor_feedback/check.py
```

Corpus SHA256: `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256: `453c3aebe91dd670315e53b55a6ba1d85708971b8c609ff1cb50e6f3a320d829`.
Producer, frozen plan, control input and checker hashes are in `audit.json`;
all candidate offsets, mandatory-code witnesses and supplied fixture keys and
inputs are in `result.json`. No historical key was fitted.
