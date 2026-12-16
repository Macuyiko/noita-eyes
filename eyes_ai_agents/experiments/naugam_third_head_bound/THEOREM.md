# A sharp eight-of-nine bound for the next input

Use N874's model and shared-second-output result. All panels share the second
head q. Let g be the common third output, distinct from the second output and
every first output. All initial read heads are distinct.

Since g is not a first output, no initial swap actively touches it. Only the
unique possible head a=initial_position(g)-D can passively touch it. Thus
at most one panel initially moves g differently. All other panels put g in
the same position after their first swap/rotation. Their second update at q
is identical, so their third heads agree. At least m-1 agree among m panels.

For the outlier, let its first head be a. Before the second update, g sits at
u0=a+D+S in the ordinary panels and v0=a+S in the outlier. Neither equals q,
because the second output is not g. Also u0 cannot be q+D: that would imply
v0=q, a contradiction. Thus the common third head is u=a+D+2S. The outlier
third head is a+2S unless v0=q+D, in which case it is q+S=a+2S-D. Therefore
u-v is respectively D or2D modulo the deck length. A zero D gives no outlier.

For the actual opening, there are nine distinct raw0 values and common raw1=66,
raw2=5. Card5 is neither66 nor any first value. Hence at least eight raw2
input positions agree CONDITIONALLY on this exact cipher. It does not force
all nine, identify a particular outlier, give named letters, or establish the
cipher assumptions. No other isomorph plaintext equality is imported.

Sharpness even with83 cards and the ORIGINAL contiguous37-input recipe:
D33/rightS8,R=0..36. Take an outlier initial head34, second head9 all rows.
Card66 initially at1 is read at9 after every first step. Card5 initially at67
ends at head0 after the common second step in untouched panels. In the
outlier it moves67->42->17. Thus its third head is17, while others use0.
The common-minus-outlier difference is -17=66=2D mod83.

Choose eight other distinct initial heads from0,2,3,4,5,6,7,8 and assign the
actual first labels there; put the outlier row's first label at34. Complete
the root arbitrarily to a permutation. These give all nine outlier placements
with the same observed27-cell opening. An all-equal construction also exists.
They are prefix fits, not full-corpus keys. Full data can impose constraints
the opening alone does not reveal.

The exclusion of initial labels is essential. The n11 negative-premise
control in PLAN.md has a common third output equal to one initial output;
one panel actively and another passively moves that card, permitting three
different third heads. The universal no-double rule and common-reset/ordinary
first-input assumptions remain essential to N874's preceding deduction.
