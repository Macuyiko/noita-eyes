# Exact local seam shuffle feasibility

Use the one-read E4/E5 gaps in N425. In pre-gap E4 card
coordinates, H holds E4's preceding card, and the E4 read
head holds its gap card. The E5 read head is unknown in these
coordinates. Constrain the before map to send H to the
preceding E5 card and the E5 read head to its gap card.
For each of four optional-swap flag pairs, solve whether
the after map is the before map composed with the two
involutions. Require injectivity on all specified pairs.
Test 15 seconds per branch, allow arbitrary starting decks,
check a planted seam and independently replay local witnesses.
Full 1036 cells loaded, raw0 external, exposed. No global fit.
