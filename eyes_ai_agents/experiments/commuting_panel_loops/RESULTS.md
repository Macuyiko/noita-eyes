# N413. Noncommuting card maps with arbitrary panel resets

A relative map from panel A to B is a shuffle-group element
expressed in two different card-label coordinates. On a path
returning to one panel the intermediate coordinates cancel.
The result is conjugate to an element of the shared shuffle
group, even when the starting deck differs by panel. If the
updates commute, two such maps based at one panel commute.

In all three equality policies, the same W4 contradiction
appears. One map is a round trip through E5. The other comes
from an alignment within W4. On input card 63, applying them
in opposite orders gives 9 and 14. The independent checker
replays both paths directly against the raw card coordinates
and checks all the equalities in the supporting runs.

For full139, no read from any of the six groups that might
switch in the 32 frozen cases is used in the certificate.
The update equalities across those groups are retained.
This excludes commuting updates under the tested policies
even with arbitrary starting decks. No key or plaintext
was recovered. All 1036 cells loaded, raw0 external, exposed.
