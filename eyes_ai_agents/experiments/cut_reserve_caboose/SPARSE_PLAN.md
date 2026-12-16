# Exact sparse-reversal Caboose recovery

Use the N564 continuous 56- and 59-eye spans, K=S=39,
separate entry decks, shared read-slot classes, and each
24-head alignment separately. Exhaust all aligned reversal
schedules with at most six reversals before the final reads.
The last update bits are still tied where specified.
First require N565's forced reversal intervals. For every
remaining schedule, intersect literal initial-slot domains
for each observed eye. Any surviving schedule gets exact
Boolean constraints on distinct entry slots, the common
read word and fixed classes. No solver timeout is imposed
inside a fixed-schedule case.

Use two literal sparse fixtures with a single active reversal
slot, one fixture per gap, and replay their known schedules
through the exact recovery. Test an adjacent-double negative.
Independently replay any target keys and freeze them before
checking outside the spans. Report every enumerated candidate
count by number of reversals. All corpus cells were exposed.
