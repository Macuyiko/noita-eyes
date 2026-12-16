# N925 cyclic-marker common-opening test

Test the concrete interpretation that a marker cut exposes a literal
opening shared by all panels bearing that marker. Require two or more
payload symbols, starting after the marker. Include a variant skipping
one additional symbol for a possible header. Test both common reading
directions and both full and body-only cycles. The marker and optional
extra symbol are excluded from the opening. Fixed choices are 0, 27,
or either of the two as interchangeable markers. A panel lacking a
marker is outside that group's test. Require at least two applicable
panels. Allow either marker occurrence on panels with both.

Store full case results for the 12 marker/direction/skip combinations
per frame. Compare
to arbitrary cuts on precisely the same panels and directions.
Enumerate all cuts on all nine panels too, to check whether there is any
shared cyclic opening elsewhere besides the stored common opening.
For contextual controls use every other label with the same total count
as either marker in that frame, without altering any ciphertext.
Report longest common opening and greatest number of panels sharing
any two-symbol start. Controls and arbitrary cuts are scope comparisons,
not an independent statistical null.

All 1,036 source cells loaded, both views recorded, raw coordinates
zero-based and header-inclusive. Tiny checks use known rotated common
opening fixtures and seeded arbitrary cycles against exhaustive cut
tuples. Independently verify target lengths with a direct prefix
comparison that does not use the producer's prefix sets. Maximum
60 seconds for the bounded census. Falsify the shared literal reset
prediction if no tested mode has a two-symbol opening. This leaves
marker uses with unrelated starts or other transformations open.
