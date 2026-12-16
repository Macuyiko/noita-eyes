# N917 propagation comparison

Compare the saved N902 control formula to exactly that formula plus position
guards on its existing five reference edges. The model remains 83 cards,
D=33, right S=8, K=41, unrestricted first head, common root. No new reference
edges or caps, language, or plaintext assumptions.

Track a Boolean for each position where a panel could differ from its
reference. After the first swap only its two positions can differ. At each
later step, a destination copies the old flag when both decks read that
destination from the same source slot. Otherwise set its flag. Both decks
then rotate. If the flag is clear at a candidate head for a shared symbol,
both decks agree on whether they read the symbol there.

Use the complete exposed 899000 source and fixed random seed 917000.
Eight nested reveal orders each expose 0, 8, 16, 32, 48, or 64 correct
initial slots. At each nonempty level also test the same slots with the
first two revealed card values exchanged. These are diagnostic controls,
not claims that the faulty assignments lack every valid key. Same assumptions
and Glucose 4 unit propagation in each arm. Record conflicts and forced
original root and head literals, counting both polarities. Total 88 queries
per arm. Compare sets on nonconflicting pairs. Allow up to 180 seconds per arm,
including load. No full search or target fitting in this experiment.

Recovery check is retention of the full planted assignment, with independent
physical replay of the saved flags and exhaustive tiny pair checks. Falsify
the encoding on a lost valid trajectory, an incorrect flag or head assertion,
or any lost baseline propagation. A practical signal is a newly forced root
bit with at most 16 correct reveals, or a new conflict on a damaged probe
at those levels. This measures unit propagation on exposed controls, with no
claim about full solving performance. Load and hash all 1,036 actual cells.
Record hashes of inputs, source key, assumptions, formula extension, and code.
Coordinates are zero-based and header-inclusive with half-open intervals.
