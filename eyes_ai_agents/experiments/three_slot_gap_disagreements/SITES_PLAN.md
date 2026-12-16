# Check the location of the sole differing read

Keep the same exact three-panel prefix model and the fixed opening.
Enforce one differing operation at a specified raw position, with every
other read in [29:50) tied. At each side of this difference impose its
own partial label map. First confirm the raw-33 optimum by replay and by
a 25-second exact solve starting from that optimum. Then test raw 34, 35
and 36 in order, with 16 workers and 55 seconds each. Use the frozen
raw-33 solution as a hint in each case. All three checks are independent
feasibility questions. A timeout at one position leaves that position
open. No full-body projections or later equality hypotheses.
