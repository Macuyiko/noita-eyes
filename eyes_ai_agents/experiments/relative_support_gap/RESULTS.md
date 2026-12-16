# N425. Required movement across the E4/E5 seam

Each fixed-head repair leaves a one-read gap between two
equal-input runs at offset one. Across that gap the relative
card map must change on at least five source cards for P4
and the retained seam, or at least four for P4_data. The
checker verifies forward and inverse card conflicts directly.

The change between the two relative maps is conjugate to
the product of one symbol shuffle and the inverse of the
other. If both gap shuffles were only their read-to-H swaps,
the product could move at most three slots because they
share H. Thus at least one of the two gap shuffles must
have an extra move. Two disjoint swaps per symbol can
change up to seven slots across the gap, so the certificate
does not exclude that budget. This result localizes a
required extra move without assuming a common reset.

All 1036 exposed cells loaded, raw zero external. No
physical shuffle or plaintext recovered.
