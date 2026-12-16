# Complete the first surviving seven-edit clock alignment

Take the first E1/W1 83-cycle path returned in raw 0 from
the frozen slack receipt. Use one chart per entry deck.
Force both charts to be permutations of 0..82. For every
aligned equal code with time offset d, enforce
right_chart[label] = left_chart[label]+d mod 83. This is
exact chart completion for that path. Gauge the first
left label to zero. Recover the input head at time t as
(chart[label]-t) mod 83. Independently replay both entire
panels using the resulting decks and heads.

Try a free alphabet and then maximum head counts of 37,
50, and 64, with 16 CP-SAT workers and 8 seconds per case.
Record UNKNOWN separately. Verify the formula on a
known-cycle plant. No fitting to any other target
alignment in this experiment. All target cells were seen.
