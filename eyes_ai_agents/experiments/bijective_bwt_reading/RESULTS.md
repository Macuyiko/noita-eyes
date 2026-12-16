# Fixed bijective-BWT inverse plus static readout: no coherent plaintext

The standard omega-order bijective BWT was implemented from Gil/Scott sections4–5:
https://arxiv.org/html/1201.3077v1 . It uses nonincreasing Lyndon factors. This is
a distinct hypothesis from N315 cyclic BWT, not a correction of its failure.
The source HTML is retained and hash-bound. No source code from outside the
workspace was executed. The inverse exists for every last column, so neither
its existence nor a successful forward roundtrip establishes a Noita mechanism.

ONE fixed assembly: engine order, exactly one external first symbol per panel,
numeric0..82collation. The full1036-cell sole corpus was loaded;1027body tokens
were inverse-transformed once, with all retained. The LF1026cycle and singleton
become two Lyndon factors of lengths1026and1; under the prescribed factor order
the singleton66 is the first decoded token. It is not dropped or established
as a marker. No primary index, rotation, reverse-reading, relabeling, extra
codec or alternative assembly was selected after decoded output was seen.

An arbitrary static83token-to-character map was fitted separately under the
unchanged EN63/FI69 case-sensitive alphanumeric-space models. Each language
passed its two fresh homophonic-key/carrier calibrations before ANYtarget fit.
All four reserved343character accuracies were97.67–99.71%, above the frozen90%
gate. Both full1027character passages per language were preflighted before fits,
at fixed offsets27000/29000 of the last20% of known books. These are known-book
calibrations with fresh keys, not blind new literary-source recovery.

All8fits completed:4plants plus2actual and2control,64starts with the same
250000annealing attempts per start,16million specified attempts in total.
Key selection used first684decoded positions only;343decoded reserve positions
were not used for selection. The transform uses the entire raw input globally,
so this is transductive/retrospective, not a raw held-out prediction. No panel
mapping of the decoded string is asserted, and no cross-split4grams are scored.

All four complete actual/control character outputs were read. They are
incoherent in English/Finnish, despite isolated short words. No plaintext lead
was identified. The source-control assembly is the same fixed N242 raw Euler
control, with previously checked raw count/bigram/copy preservation, but its
inverse factors and every decoded statistic need not match the target. One
control and these scores are not p-values or meanings:

| Language | Case | Prefix total | Reserve total |
|---|---|---:|---:|
| en | actual | -2329.311 | -1828.262 |
| en | control | -2330.777 | -1916.642 |
| fi | actual | -2101.410 | -1488.921 |
| fi | control | -2094.185 | -1593.967 |

Before target admission, the forward Duval/concatenation-comparator algorithm
and inverse cycle-threading algorithm pass both directions on all1092ternary
strings/columns of lengths1..6 (2184roundtrip checks), including periodic and
duplicate factors. An independent checker uses brute recursive Lyndon
factorization on tiny cases, periodic comparison for omega order, sorted indexed
occurrences and inverse LF traversal/minimal cycle rotations/descending factor
sort for inversion. It checks all actual/control/plant transforms and complete
forward roundtrips, preserves all token counts, verifies source passages and
static keys, recomputes all selected scores with scalarCounters, and checks
selection, text, accuracy and source/input/key/model/plan/code hashes.
The language builder is shared; nonselected restart keys and all individual
annealing proposals were not independently audited. No original key is recovered.

Raw coordinates0based/header-inclusive/half-open. Decoded indices0based over
the whole joined string, explicitly a different coordinate system. Every actual
cell and header-derived motivation had prior exposure. N316was a post hoc
conditional rank, not independent evidence for BBWT. N315all-primary cyclic
format rejection remains unchanged. This test leaves other alphabet orders,
models, languages and preprocessing open; it does not exclude BBWT broadly.

Decision: no extension to alternative factor ordering, panel orders, shifts or
new character profiles from these failed readings. Guaranteed inversion has
not supplied the missing semantic evidence. Exact selected outputs and hashes
are in result.json; independent check.json and manual review.json bind those
outputs. Reproduce run.py then check.py with uv numpy2.3.5/numba0.62.1/Python
-Xutf8-B. The goal remains unsolved.
