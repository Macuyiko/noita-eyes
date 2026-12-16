# Previous-eye classes as visible state
Test a simpler decoder whose state after each read is
a fixed class of its emitted symbol. A common reset
is used at raw1. Equal-input occurrences with equal
current symbols must have equal preceding classes,
by reversible input updates. Distinct current symbols
require distinct preceding and successor classes.
Every observed bigram needs distinct classes under
universal no-doubles. Rebuild the quotient graph for
both gaps and both policies, and test four through
twelve colors with a fixed 10-second native budget.
Use the minimum found color count as a lower bound
on this visible-state mechanism only. A coloring does
not establish an alphabet code or full key.
