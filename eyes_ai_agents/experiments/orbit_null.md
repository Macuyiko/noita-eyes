# N2161. How informative was the spacing failure?

Coordinates and model as N2160, four starts E2 45/80 and W1 40/70,
raw zero based. Retrospective. Count orders passing the first two
distance rules using only the 15 labels from columns 0,1,2,4. Then
test both ring assignments for column 11. The earlier N2158 count of
ten also required extra orbit memberships. Here the first stage has
13 orders and the final stage has zero.

All 2921 orders are tested on each global renaming. One permutation
is applied consistently to ciphertext symbols, equivalently the inverse
permutation to the order inventory. Repeats, overlaps, panel alignments
and all relative positions remain intact. Within-bucket permutations
also keep the high base-five digit. Each whole inventory counts once.

| Data | Initial median | Median final order/side pairs | Entirely rejected |
| --- | ---: | ---: | ---: |
| Eyes | 13 | 0 | 1/1 |
| Full renaming | 26.5 | 2 | 13/64 |
| High digit preserved | 31.5 | 4 | 6/64 |

In both control groups 12/64 have at most 13 initial orders. Six
constructed inventories recover the planted order. The original solver
attempt did not decide a control. The completed run uses interval
membership counts for interchangeable free labels and verifies each
positive by expanding to a concrete partition. All search cases decided.

Condition on the first 15 labels. The initial shortlist remains fixed
when globally permuting any other labels. Keeping the last column's
unordered set, 8/24 possible assignments to the four copies are rejected,
including the observed one. Drawing four distinct labels from the other
68 instead, 280/1024 trials fail, or 171/1024 when preserving high digits.
With three of four last labels fixed, the numbers of feasible values
among 65 alternatives including the actual label are 48,20,58,13 in
start order. None includes the observed value. All these are necessary
spacing tests. No particular replacement label or transcription edit is
justified. The exclusion of those mechanisms remains exact. Its occurrence
is fairly ordinary under global renaming, so this is weak guidance for
choosing the next mechanism.

Run uv.exe run --no-project --with ortools python -B experiments/orbit_null.py
then likewise orbit_last.py. JSON files include hashes, random seed
and individual outcomes. No independence claim for similar orders or
a prospective significance test.
