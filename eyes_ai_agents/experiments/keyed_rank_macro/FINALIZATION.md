# Post-crash finalization; no new fitting or replacement passages

The frozen N14 runner completed five 16-million-proposal fits, all failed,
then crashed at fi_space plant1 with `ValueError: max() iterable argument is
empty` in the inherited plant generator. The cause is inadequate frozen
resource length, not a solver exclusion: the final20% has31,095 characters
for fi_space and26,512 for fi_letters. Offsets33,000 and both fi_letters
offsets30,000/33,000 provide zero available characters, not the required1,036.
The first fi_space passage at30,000 does contain the full1,036 and its completed
fit is retained.

Preserve the original runner, protocol and partial JSON byte-for-byte. Do not
rerun its five fits, choose other offsets, extend the source or call an
unavailable case a failed recovery gate. Create a separate finalized report
that copies every existing fit unchanged and marks exactly the three remaining
cases UNAVAILABLE_FROZEN_TEXT, passed=null, with exact available lengths.
All mode admissions remain false. This is an incomplete eight-case experiment
with five genuine failures, not eight failures or a completed successful gate.
There were no real or null-control fits.

The original partial report retains run_status=running as evidence of the
interrupted process; the new report explicitly records the crash/finalization.
Hash-link parent report, code, protocol and finalizer. The independent auditor
must verify all80 completed restart keys and scores, all five gate failures,
all three source shortages and exact preservation of existing result entries.
No model/score/budget/selection change is authorized. This input-design error
is a reason to record the bounded experiment as incomplete, not silently fix
its calibration after observing failures. Further recovery needs a separately
justified protocol; the overall puzzle-solving goal remains unfinished.
