# Homophones fit the early and late ratio alignments, with strongly skewed meanings

The best checked full chart permits **41 observed plaintext meanings**
while meeting the exact early-code requirements and all 88 hypothesized
plaintext ties. In that chart, one meaning covers **528 of the 1,000**
scored cells and appears in a run of 29 consecutive cells. No choice of
letter names can alter those repetitions. This is compatibility with
a fairly large alphabet, and the fitted examples have highly skewed
meaning frequencies.

## Partial bounds over all early charts

N1150 fixes 58 ranks in 144 possible ways under the four early
equal-code copies and the E1/W1 stutter with just one latent-code
disagreement. For each assignment keep the other 25 ranks free. Link
triples that give the same determined ratio or whose plaintext meanings
are assumed equal. A triple whose rank is undetermined still links
identical occurrences, and every A–B–A return has the chart-independent
ratio −1. A connected component of ratio codes must receive one meaning.
Counting all 82 codes, including any unused ones, gives an upper bound
for any full completion of the ranks.

| Extra plaintext ties imposed | Capacity upper bounds across the 144 partial charts |
|---|---:|
| E1/W1 stutter at raw 38 only | 81 |
| Stutter and 31 W4/E5 pre-junction ties | 78–79 |
| Stutter and 56 late-triangle ties | 68–70 |
| All 88 | 65–67 |

Removing any one of the 87 late ties raises the largest upper bound
to at most 68. These bounds alone leave room for 37 meanings.
The triangle uses two ties per aligned column, enough to tie all
three copies. Every scored interval has its initial relative frame
inside the corresponding window. Early equal-code constraints are
unchanged across these comparisons.

## Full completions

The best of 4,608 fixed-seed random completions allowed 26 meanings.
Two 30,000-proposal optimizations per placement changed only the 25
free ranks and improved the best observed number to 41. The objective
was 20 times capacity minus the number of latent codes in the largest
component. At the selected key the largest component contains 38 codes.
The audit confirmed all 41 meanings occur in the scored cells.

Of the 288 optimization endpoints, 155 allow at least 37 observed
meanings. Each of those 155 forces a run of at least 15 consecutive
identical meanings and a single meaning on at least 481 of 1,000 cells.
The two minima can occur on different charts. These are properties of
the checked endpoints. The exact partial-chart bounds do not yet
force comparable repetitions for arbitrary completions. Merging
additional classes can only increase the repetition measures.

The audit reconstructed the 144 partial charts, directly checked
13,104 partial profiles and single-deletion cases, replayed all 4,608
random completions and 288 optimized endpoints, and checked six
known-partition cases. It recomputed endpoint scores without
replaying the annealing trajectories.

All 1,036 Eyes symbols were loaded. Relative-code scoring uses raw
[4:n), zero-based, header-inclusive and half-open. All selected ties
are retrospective and hypothetical. Input, code, result and key
hashes are in the JSON receipts. Having enough classes to name 41
letters or tokens does not establish a readable or historical key.
