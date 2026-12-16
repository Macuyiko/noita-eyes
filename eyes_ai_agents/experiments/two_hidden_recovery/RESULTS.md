# N433. Full two-hidden-slot key search

The model shares one initial deck and uses at most two disjoint
swaps per fixed head. Each symbol chooses one of two permanently
unread destinations. The model imposes the retained seam policy,
both forced seam slots, the mandatory destination change, and
the asymmetric extra swap across the gap.

The 231-cell E4/E5 subset produced UNKNOWN after 45 seconds
with 11,078 assertions. The full 1027-cell body produced UNKNOWN
after 120 seconds with 49,229 assertions. Neither returned a
key. A planted small example yielded a compatible key verified
by independent physical replay. The immediate-repeat negative
was unsatisfiable. Small-fixture success does not establish blind
full-size recovery. The search uses a common reset and does not
test independent resets. All 1036 cells loaded, raw0 external,
all exposed. No plaintext, key or mechanism exclusion.
