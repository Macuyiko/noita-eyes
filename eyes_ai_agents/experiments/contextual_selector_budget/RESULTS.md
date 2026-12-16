# Two selector meanings per eye

Allow an eye to identify one or two selectors, depending
on the cipher's state. The 83 observed eyes are the
complete alphabet. There are 37 selectors, each needing
at least two distinct possible output eyes if all inputs
are always available and the cipher guarantees no doubles.
Assume equal selectors at the eight passage alignments from
N1097. The full 1,036-cell corpus is the sole target.
Coordinates are zero-based, header-inclusive and half-open.
The corpus and all of these alignments were previously exposed.

## How many eyes need the second meaning?

Retaining every aligned pair requires **at least 43 eyes
with two meanings** in the full policy, or **at least 41**
after trimming every alignment's first cell. Verified
assignments use 63 and 62, respectively. Those assignments
give meanings to all occurrences, use all 37 selectors
and honor all chosen alignments. They do not encode state
transitions and are only witnesses for this assignment problem.

For a first bound, split each ambiguous eye into two
vertices representing its meanings. The resulting graph
has at least 37 components, one per selector or more.
Identifying the split vertices collapses at most one
component per ambiguous eye, and recovers the original
three-component graph. Thus at least 34 eyes must split.

For the tighter bound, give each label a nonnegative
price p and each selector's group a charge rho for each
member above two. Use the N1097 verified cut inequality
to bound the weight inside every group by its total price
and excess charge. In a cover with at most A ambiguous
eyes, the price sum is at most the original label prices,
plus the A largest prices, plus (9+A) times rho. Reprice
both the raw pair graphs and the graphs containing
every implied pair from each group of tied positions.
These implied constraints enforce transitivity of the
equal-selector assumptions. They are not independent
statistical support from the corpus.

The strongest full certificate, at 42 ambiguous eyes,
allows implied weight at most 301.106, below the required
302. The strongest trimmed certificate, at 40 ambiguous
eyes, allows at most 280.709, below 288. Smaller ambiguity
budgets cannot increase these upper bounds. The audit
checks all 2,460 new flow certificates in addition to the
reused certificates. All weighted counts count occurrences
and have no probabilistic interpretation.

For partial repair, use only the raw pairs. These are
certified lower bounds on how many proposed equalities
must break, without adding the transitively implied pairs.

| Eyes with a second meaning, at most | Full repairs, at least | Trimmed repairs, at least |
|---:|---:|---:|
| 0 | 135 | 130 |
| 8 | 99 | 94 |
| 16 | 73 | 69 |
| 24 | 46 | 43 |
| 32 | 20 | 18 |

## Can the second meaning follow a simple clock?

For a phase lookup, selector meaning is a function of
the current eye and position modulo the clock length.
Allow a separate starting phase for each panel. Additional
hidden state could still choose the emitted eye among
the possibilities for a selector.

For period two, merge eye-phase cells for every assumed
alignment. Each resulting component uses one selector.
Singleton-eye components must be joined to a component
with at least one other eye. Counting possible groups
for all 256 relative phase choices gives an exact maximum
of 20 selectors in the full policy and 22 in the trimmed
policy, even allowing phase entries unobserved in the
corpus. A common starting phase reduces those maxima
to 19 and 20.

For period three, a deterministic bounded search merges
eye-phase cells to ensure that each eye has at most two
distinct meanings. Both policies have an explicit table
with 37 selectors all observed, 68 ambiguous eyes and
every palette containing at least two different eyes.
The audit checks every cell and every proposed equality.
The shortest feasible period for this assignment model
is therefore three when panel-specific phases are allowed.

Price separation used the specified integer ambiguity
budgets and up to ten rounds per case. The three-phase
search used the first successful seed from a budget of
2,000 per policy. The certificate and the table are
scope-limited. Neither certifies a reversible encoder,
an original key, a language or a plaintext.
