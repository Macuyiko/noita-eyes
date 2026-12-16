# Post-result printing failure

The one frozen run completed calibration, all center enumerations, and wrote
results/report.json, then exited1 while printing min/max support bounds because
there were ZERO binary bank solutions. This empty set was a possible scientific
outcome, but the final cosmetic print did not handle it. Preserve the original
code/report and do not rerun or count this as a normal-exit process. The saved
report's exact content must be independently checked before drawing conclusions.
No computation was interrupted, replaced, resampled or extended after this error.
