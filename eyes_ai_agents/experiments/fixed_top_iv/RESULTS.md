# N174: fixed-top IV-swap search audited; no recovered message

Both prefrozen English modes passed their synthetic recovery gates. Neither
training-selected Eyes decoder produced coherent complete messages. This is
a scoped heuristic result, not a cipher, language or header-role exclusion.

Model: a common arbitrary 83-card initial deck has unknown top card u.
The first raw symbol h is an IV swap output, with a self-swap allowed.
Each plaintext letter selects a non-top physical slot, emits its card and
swaps that slot with the top. A shared homophonic slot map supplies letters.
Initial order is absorbed into F except u: from the variable-pivot base
carrier b, use h when b=u and otherwise b. F[u] is unused and hashed as
null. SEMANTICS.md gives the model-conditional reduction and control proof.
Any nonrepeat stream is mechanically compatible; replay alone proves no
meaning or historical mechanism. This differs from N173 variable pivot.

Fresh calibration uses two final-20% passages per normalization of the same
cached English book, offsets48000/49500, plus equivalent global relabelings.
These are two source passages per mode, not four independent source texts.
Workers recover unknown u and F without source truth. Known-text prefix
head oracles were singleton; all selected calibration heads matched them.
Recovery thresholds were >=90% prefix and suffix characters, not exact
letter-map or physical-order recovery. Human truth exposure is documented
in MANUAL_REVIEW.md; both pair fits froze before automated evaluation.

| Mode | Calibration prefix /679 | Calibration suffix /348 | Actual u | Controls beaten train/suffix /16 |
|---|---|---|---|---|
| en_letters | 674,674,675,675 | 347,347,345,345 | 77 | 13/2 |

en_letters: selected training score -1704.6684034625653, suffix score -1476.993268151905; normalized key SHA256 cd73ded5a4d263fb258db6a8adbf7c241309dd2d59b0a35e6fd52ae9fd8e0232.
| en_space | 678,678,678,678 | 341,341,346,346 | 10 | 1/6 |

en_space: selected training score -1979.2427856337283, suffix score -1741.1906847274015; normalized key SHA256 00bcf3b9055501798d54f7a5ee9135287a8506d89761bae4d49af0b06b5a4efc.

All16 new joint controls were admitted. They preserve per-panel raw AND
base-carrier prefix/suffix counts and literal pinned contexts, headers,
equality/history and no doubles. Conditional carrier counts and pins are
independently checked for ALL83 head choices, not just selected heads.
Changed raw cells:137,130,134,106,126,119,115,112,120,110,148,110,127,124,113,130.
Same12x500000-attempt search and training-only selection apply to every
case. All42 fits/504 restarts/252million proposals completed; no retries,
extra seeds or suffix refits. Score ranks are descriptive, not pvalues.

The independent checker imports no producer, codec, engine or worker.
It replays all161668 tiny physical cases/646672 body cells and the complete
producer mechanics receipt,49296 known-key related-view cells,4108 source
body draws,25 input geometries with all83 head tensors, source RNG/oracles,
all1512 saved initial/best/final head/map states, scalar language scores,
selection/counters and continuous physical prefix/suffix decoding.
Two independent512-step traces check all four move types and RNG decisions;
three damaged fit artifacts are rejected. It does not replay every one of
the252million compiled proposals or prove global optimization.

Sole data/corpus.json retains all1036 raw cells. Fullpos0 supplies IV state;
1027 body cells remain. Fit full[1:floor(2*n/3))679, original suffix348;
state is continuous at the cut. Coordinates are zero-based/header-inclusive/
half-open unless body b=fullpos-1 is explicitly named. All actual data and
book resources were previously exposed: retrospective evaluation only.
No HTTP, game execution, foreign code or external contact occurred.
No mechanism, historical key, plaintext, language or solution is established.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 44ab1cafccaa76f51992a13dd1c0cd2395b7d949b11f5e98a2b2a70b143f54b1 |
| SEMANTICS.md | c1d8163a8ed161547a0cd4912bdb42ea7812cd6c720ce6c99587712f977e29f4 |
| codec.py | 86fcf783b1470969810109e63531782f0747b1c43f62cd6f83e4a152cd02f5cb |
| engine.py | a6c72e2b50edb0e442115c428fb65b51e1f4c2aa7648dc70076e3cbd1ce973a9 |
| worker.py | d085871a51542183f414dbd524da2dd977d5bfea77bf19dac105d94bf1758551 |
| prepare.py | d47165288e0ad6ae423da1cec91abfc00603104f64fe959087e4c46d833aecfa |
| mechanics_receipt.py | 574a57a2d27ca4c57ee1b5b3b8fb3245d17d247c7ed558648c8e6bbf1635ec8c |
| mechanics_receipt.json | 15fb948c91d236eefb1a9d474bc8fe643aca457920e05a329f7dfb52806347c2 |
| run.py | cefa393a893bc07a0667ef8e992c2cb16dbe858ff64c28c76c40946d55ac4291 |
| inputs.json | 908250d37afa8acd8155a513688f2ecea29916a14611acce4b23f506053eec51 |
| en_letters_model.npz | f5ed25347460a923a733dfc2d868d0a426488893a5bacc7f04736c55ae6a0608 |
| en_space_model.npz | afbd0d0aad11fce7c24ad37501a022e8bf13fede49cc3cb6c1d0268201302011 |
| en_letters_trace.npz | 9ec02424f4db48cbcbc5d2dbe2260bce37fb7bfe920690c090bd20f0835132de |
| en_space_trace.npz | 20c0d917ad81624032ada73a4bb16b184e956b299b60aaaab2a736c1f291417a |
| preflight_audit.json | 700e1f1db8a5ed3ccae068aeed29310469fdf87ff2f2702fc46b8b76fe113f55 |
| report.json | 59745c5cdc5ad382d7e5b74dee58817e0db2830f7c70f40d0f5e54d8033fa0fc |
| check.py | bec3e7b84737f383bf3a77982f4ea5300c058d97a9364991ee55eab964dc001d |
| audit.json | 42ebd67e20f11838d23e06712d053ea14c54e40a6f600c9131e82d2cbe931481 |
| review.py | a9ec053d97c5b664c69fa62fdfedf50cbb7747a5a28ad0fb4bed2802df5c0c48 |
| review.json | 421f5ad6e3269bb0472e8c1918d4d2bbf6fe0980d1cf9440888a0c829d8ffe37 |
| MANUAL_REVIEW.md | b26d49a9c23fa4ef8600b7491b085f6b4cb779222aadbec88554f732c006e309 |
| TARGET_OUTPUT_en_letters.txt | 4bc6e144d165a67e28c2116e7e11bace36c07af6352f17a3e5fe42ecd0cd7091 |
| TARGET_OUTPUT_en_space.txt | 0b3c06d8cfcd2a08620dc69289be44758eb9e50309d6d09cb6d9619dc5d8de47 |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
