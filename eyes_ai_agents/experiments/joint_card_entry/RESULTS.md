# N706: cyclic partition plus physical entry conditions remains compatible

A new partition satisfies all four frozen relative face maps, exact C3 internal
rotations, full-body pivot taboo across auxiliary outputs, and the physical
entry-card condition that rejected N704. This is still necessary-condition
compatibility, not an initial deck, input history, key or plaintext recovery.

Actual full1036 phase: COMPATIBLE in7.0405s, one candidate, zero parity cuts.
Auxiliary symbols fitted as36/39. Model4377variables11341constraints;
24 guarded predecessor pairs use12 image variables. Native6.93644s;
search began1.01s with16workers,177972reportedbranches13264conflicts.
The1.01s includes presolve/loading; no pure presolve time is claimed.
All substantial phases used seed706,16workers,180second budget, no hints.

Both fresh full-recipe controls passed, seeds706000/706001,7.794/3.387s;
one candidate and zero cuts each. Search began1.12/1.02s. Known true keys
also pass every new guarded entry condition. Twelve tiny cases match exhaustive
3360partition/orientation checks, including four parity negatives exercising
cut-then-INFEASIBLE; the114688prefix/auxiliary guard activation cases agree
with direct last-normal lookup. Independent flat physical history replay,
all shared input ties, raw maps, full interval taboo, guarded predecessor
enumeration, direct entry transport, quotient/face permutations, C3 order and
commutation, hashes and cut proofs PASS. Driver18.583s.

The actual fitted card partition was not fixed beforehand; inference used the
entry constraints prospectively. Unlike N705, this is not rejection followed by
changing a frozen key's verdict. No speed improvement is attributed to parity
cuts, since all full phases needed zero. Positive controls establish ability to
find necessary witnesses, not ability to recover their genuine recipe keys.

Scope: sole unchanged data/corpus.json, all1036 symbols. Raw positions zero-based,
header-inclusive, half-open; body[1:L). Equal-selector words remain hypotheses:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
All data previously exposed; no blind prediction. Frozen PLAN.md and result.json
retain exact input/code hashes and full traces. Reproduce with uv run --no-project
--with ortools==9.15.6755 python -B experiments/joint_card_entry/run.py;
independent audit uses standard-library audit.py in this folder.

- Corpus SHA256:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Result SHA256:8865bbc44545da7d8471701d7589031de412255061d439595b44f60b33e06255
- Native candidate SHA256:c388ea592fb5face819d8949745ef19a087082b375215ca24dfcf0438a0316e9
- Complete C3 compatibility key SHA256:ffae28d1a634738cdc4456a3195b4d92a851bc5aeafe343b278e4ef7e7c3547f
- Independent auditor SHA256:e8b08ec0a1a14c9d3de28f07f40ad37217e7bfd571e3e0700d9cce04475a83bc

Next stronger check: actual position-selector history of the repeated E2 word,
allowing all initial pivot identities and arbitrary initial deck orders. The
entry maps alone do not enforce what the full prefixes did to those positions.
