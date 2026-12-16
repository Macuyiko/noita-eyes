# N2257. Alphabet cost of the N2256 stutters

Same exposed real prefixes and 1000 controls, raw zero-based header-inclusive
E1/W1 [1,50), E4/E5 [1,43), shared raw 1 reset. One shared key per case,
4 and 8 aligned substitution ceilings, no other plaintext ties. Minimize
the number of distinct input positions used on the 182 reads. No prediction.
See hold2_null.md for generation, seeds, prior exclusions and limitations.

## Budget and validation

Skip only the 379 mathematically excluded cases from the earlier audit.
Use the same candidate seeds and shift schedule across the other cases.
Sample shortest phase-difference paths, alternating whether to favor
fewer edits under matching outputs. Accept any optimal terminal phase.
The first 64 starts favor (17,19), previously successful on real data.
Pack connected components of positions constrained by equal inputs onto
the 82-slot ring. Refine one or two component translations at a time,
allowing occasional uphill steps. Minimize the union of input positions,
requiring consistent class assignments. This is heuristic, including
the choice of class bits at neutral steps. No optimality claim.

First pass 256 attempts then 16 x 2048 moves cycling through best starts.
The target reached 23. Because this missed its earlier 22, extend all
cases equally to 2048 attempts including reversed shift order on some
later starts and 32 x 4096 moves. Separately refine every saved N2256
witness with 16 x 2048 moves. Keep the best across passes. The extended
fresh pass alone also gives the target 20. Both fresh and combined results
are reported because the extra pass was chosen after seeing the first.

| scheme | old fits | fresh <=22 of old | fresh <=20 of old | combined <=22 of old | combined <=20 of old |
|---|---:|---:|---:|---:|---:|
| Fixed equal cells | 358 | 358 | 259 | 358 | 276 |
| Shuffled equal cells | 178 | 178 | 155 | 178 | 158 |

| scheme (500 each) | combined fit | <=22 | <=20 | <20 | edit exclusions | no witness, open |
|---|---:|---:|---:|---:|---:|---:|
| Fixed equal cells | 378 | 377 | 279 | 81 | 120 | 2 |
| Shuffled equal cells | 197 | 196 | 173 | 100 | 259 | 44 |

Combined medians among witnessed fits are 20 and 19. These are counts
of constructions, lower bounds on how many controls permit those caps.
Control schemes are conditional on the literal mask and panel histograms.
The 20-input target key uses shifts (39,37) with four and eight edits.
No full-corpus inference. Neither 22 nor 20 distinguishes the target here.

Compile experiments/hold2_size.c via Zig cc -O3 -march=native -shared
to tmp/hold2_size.dll on Windows. Run hold2_size.py, hold2_deep.py and
hold2_size_audit.py in order. The audit regenerates every control, checks
hashes, decrypts all retained fresh and combined keys via inverse positions,
and verifies exact input usage and edits. The audit JSON includes the
real key, summary and hashes. The JSONL files include witness keys.
