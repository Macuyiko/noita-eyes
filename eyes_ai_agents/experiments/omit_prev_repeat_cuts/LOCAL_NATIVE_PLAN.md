# Resolve the 18 local W1S caps at the first admissible long cut

The first allowed W1S cut beyond one is 19. For each capped rule,
test whether an exact unequal-slot prefix of length 19 can produce
the two observed repetition patterns with independent entry decks.
Use a separate C++ position search with the same local relaxation.
Stop on the first witness. Limit each rule to 10 million nodes and
six seconds. Use up to eight workers and a 60-second outer cap.
Run an independent long positive fixture and cross-check the tool
on completed reference bounds. A completed negative closes all
longer startup cuts for that rule. Existing native query receipts
remain frozen. No full-panel target fit is performed by this test.
