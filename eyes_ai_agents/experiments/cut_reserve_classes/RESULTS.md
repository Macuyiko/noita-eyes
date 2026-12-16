# Shared reversal classes and continuous openings

Across the 30 distinct 18-eye motifs with four or more repeated
positions, each of the ten settings retains some common class
assignments when the motifs can start with separate decks.
The tightest domain is 186 of 256 at (8,26). Every domain rejects
constant classes, and five reject a single reversal-enabled slot.
Exact surviving masks, window coordinates and input hashes are saved.
The first enumerator was interrupted after its first result because
the assignment search was expensive. An augmenting-path matching
implementation reproduced that result and completed all ten cases.
The mask implementation agreed with direct literal enumeration on
366 smaller parameter-pattern cases. Literal plants and exact
global label renaming passed.

With the classes restricted to those lists, the continuous
common-reset model is infeasible on all nine raw[1:27) prefixes
for every one of the ten settings. The blind 26-eye plants and
their renamings recovered keys at K=8 and K=10. With no class-mask
restrictions at the same five-second budget, nine target settings
are also infeasible. The unrestricted (10,29) run is UNKNOWN.
That comparison was added after the restricted results, so most
of the gain over N558 cannot be attributed to the mask pruning
alone. The solver verdicts do not have external proof certificates.

Together with N553–N558, this excludes K below 11 in the
common-reset raw0-external full-reserve model with automatic no
doubles. Reflected cuts are equivalent. No plaintext equalities
were assumed. The full 1,036-cell corpus was exposed. Some motif
constraints are later than raw26, so the combined test uses
information outside the opening. No target key or plaintext
was recovered. Raw coordinates are zero-based, header-inclusive,
and half-open.
