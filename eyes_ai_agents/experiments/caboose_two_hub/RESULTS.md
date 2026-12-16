# Disjoint fixed swap banks cannot replay the W1 Caboose bridge

A fixed head in this model swaps with its own bank's hub.
The banks are disjoint, so each card stays in its initial
bank for the whole passage. Tying the same head at two
positions forces the two emitted labels into the same bank.

For either Caboose gap, both copies of W1 with the four
intervening cells exclude two banks. This holds with an
arbitrary entry deck at W1 raw 40. In the two-panel test,
all 8,192 binary assignments per gap already fail on W1.
The planted two-bank repeated word and bridge passed,
along with the consecutive-repeat negative fixture.

The result extends to any number of fixed independent
banks if all 26 W1 head pairs are imposed. When both skipped
head pairs are tied, the same W1 hypothesis arises for both
gaps. The ties create 19 groups of labels that cannot be
split across banks. Of 524,287 nonempty combinations, only
79 are valid individual banks. Seven groups are absent
from every one of those 79. One example is the group
containing labels 6, 44, and 46. An exact cover is therefore
impossible, with or without a physical slot budget.
The W1-only exclusion does not require any E2 equality.

For each candidate bank, project the continuous W1 span
onto its labels. A repeat must use the head immediately
after the previous occurrence in that projected stream.
That head cannot have been touched since it received the
card. A first appearance may reuse a head only if it
returns the initial unseen hub card. These requirements
are checked by merging the mandatory head equalities and
replaying anonymous initial cards. If an intervening head
use or a forbidden first-appearance reuse is already
forced, further merging cannot repair it.

Independent set-merging and symbolic replay classified
all W1 bank masks. The result concerns W1[40:96) with
heads tied between starts 40 and 70. Positions are zero-based
and header-inclusive. All 1036 previously exposed corpus
cells loaded. Exact input and program hashes are retained
with the results. This excludes fixed independent banks
under the named alignments. A card-transfer rule or a
state-dependent choice of head is outside the test.

Removing both skipped-head ties leaves the extra cells in
the chronology but lets each choose its own head and bank.
This weaker hypothesis also fails with any number of hubs.
Each gap has 21 forced card groups. Gap 11 has 301 valid
banks and six uncovered groups; gap 12 has 543 valid banks
and seven uncovered groups. Two independently implemented
physical checks agreed on every mask surviving the adjacent
repeat screen. The six groups uncovered in both include
{6,44,46}. See sensitivity_result.json.
