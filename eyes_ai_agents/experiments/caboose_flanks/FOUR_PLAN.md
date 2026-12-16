# Four-copy gap check

The first flank pass found a repeated pair at E2 relative
offsets 12 and 17 and at W1 relative offsets 14 and 19.
Use the four W1/E2 copies and compare full equality patterns
over 21 normalized cells including the original nine. Test
one deletion of length 1..3 at each raw relative boundary
9..20, on both W1 copies or both E2 copies, plus no deletion.
All four starts and horizons fixed. Score the number of initial
cells with identical equality patterns and report every full
match. This is a retrospective endpoint candidate, not source
authentication or plaintext inference.
