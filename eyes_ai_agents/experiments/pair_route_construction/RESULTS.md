# Constructive two-eye route key with 37 heads

The greedy construction built a physical key with 45 hidden
slots and 38 read heads. It starts with one default route and
extracts classes whose hidden initial card can be released
in every required panel. It checks repeated-eye returns on
the extracted class and on the remaining default before
committing each change. The frozen run used 64 restarts
and 10,895 attempted splits.

One exact binary split of the largest remaining route
provided a 46th hidden slot. The split retains initial card
71 for the old route and assigns initial card 31 to the
new route. All other routes remain as before. This meets
the 37-head target that timed out in N479. It does not
establish the minimum number of heads.

The independent encoder and decoder each reproduced all
1027 body eyes from one shared starting deck. Each of the
37 available heads is used. The lookup has 844 observed
previous/current-eye entries, and the largest route handles
397 reads. The key was fitted to all exposed eyes and
satisfies only 24 of 139 full legacy groups, or 24 of 138
under either repair. These groups were unused in fitting.
The replay is evidence of model flexibility, with no
language mapping or historical key identification.

All 1036 exposed cells were loaded. Raw 0 is external and
the first context uses a sentinel. Head sequences use
body indices. No prediction split. The key is in split.json
and the physical replay receipt is in check.json. Input
and program hashes are in the result files.
