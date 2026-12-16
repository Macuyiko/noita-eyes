# Binary next-read times and a full E2 head-edge verdict

This trial covers only the three-parent backbone [0,1,0].
Two named parents attach to the spare and the third attaches
to one parent's head. The fixed 83-card model allows an arbitrary
entry deck and at most 38 anonymous leaves. Full E2 raw [3:118)
retains all 30 H1 input ties.

| PaInleSS run | Result | Elapsed |
| --- | --- | --- |
| Known-pinned source | Verified physical replay | 10.50 s |
| Blind source | Verified physical replay | 46.39 s |
| Actual Eyes E2 | Native UNSAT | 34.05 s |

Sixteen workers contributed conflicts and decisions in both
blind runs. With binary time domains, the actual formula uses
163,084 variables and 1,591,845 clauses. The encode/decode audit
regenerates the CNFs, checks every returned model clause, and
independently replays and reverses both witnesses. The two encodings
agree on all 520 tiny checks. The paired result changes the encoding
and solver engine, so it supplies no isolated speedup attribution.

Standalone proof-enabled Kissat gives UNSAT on the exact same
formula in 67.37 s. The Windows checker read about 1.74 MB of
the 259,739,751-byte proof and reported no conflict. The first
embedded DOS EOF byte falls at offset 1,738,737. A separate Linux
check reads the original unchanged binary proof against the same
formula. It parses all 259,739,751 bytes and finds the empty clause,
then times out during backward verification after 180.60 s.
The head-edge verdict therefore remains preliminary. Neither a
checker exit code of zero on timeout nor the two native solver
verdicts establish a verified exclusion.

The full 1,036-cell corpus was exposed. Coordinates are zero-based,
header-inclusive and half-open. No common deck, H2/H3 ties, plaintext
guess, or historical key was used.
